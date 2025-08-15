from flask import Flask, jsonify, request
import psycopg2
from psycopg2 import OperationalError
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
import os
import time
from datetime import datetime

# Carrega variáveis do .env
load_dotenv()

app = Flask(__name__)

# Configurações do banco via .env
DB_HOST = os.getenv("POSTGRES_HOST")
DB_NAME = os.getenv("POSTGRES_DB")
DB_USER = os.getenv("POSTGRES_USER")
DB_PASS = os.getenv("POSTGRES_PASSWORD")
DB_PORT = os.getenv("POSTGRES_PORT", 5432)

def wait_for_db(max_attempts=30):
    """Aguarda o banco estar pronto"""
    for attempt in range(max_attempts):
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASS,
                port=DB_PORT
            )
            conn.close()
            print("Banco de dados pronto!")
            return True
        except OperationalError:
            print(f"Tentativa {attempt + 1}/{max_attempts} - Aguardando banco...")
            time.sleep(2)
    return False

def get_db_connection():
    """Conecta ao PostgreSQL com cursor que retorna dicionários"""
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            port=DB_PORT,
            cursor_factory=RealDictCursor
        )
        return conn
    except OperationalError as e:
        print(f"Erro ao conectar: {e}")
        return None

def init_db():
    """Inicializa as tabelas do banco"""
    conn = get_db_connection()
    if conn:
        try:
            cur = conn.cursor()
            # Criar tabela de usuários
            cur.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id SERIAL PRIMARY KEY,
                    nome VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    idade INTEGER,
                    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Criar tabela de produtos
            cur.execute("""
                CREATE TABLE IF NOT EXISTS produtos (
                    id SERIAL PRIMARY KEY,
                    nome VARCHAR(100) NOT NULL,
                    preco DECIMAL(10,2) NOT NULL,
                    categoria VARCHAR(50),
                    estoque INTEGER DEFAULT 0,
                    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
            print("Tabelas criadas/verificadas com sucesso!")
        except Exception as e:
            print(f"Erro ao criar tabelas: {e}")
            conn.rollback()
        finally:
            cur.close()
            conn.close()

# ================== ENDPOINTS BÁSICOS ==================

@app.route("/")
def home():
    conn = get_db_connection()
    if conn:
        conn.close()
        return jsonify({
            "status": "conectado ao banco com sucesso!",
            "timestamp": datetime.now().isoformat(),
            "endpoints": {
                "usuarios": "/api/usuarios",
                "produtos": "/api/produtos",
                "health": "/health"
            }
        })
    else:
        return jsonify({"status": "falha na conexão com o banco"}), 500

@app.route("/health")
def health():
    """Endpoint de health check"""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})

# ================== CRUD USUÁRIOS ==================

@app.route("/api/usuarios", methods=["GET"])
def listar_usuarios():
    """Lista todos os usuários"""
    conn = get_db_connection()
    if not conn:
        return jsonify({"erro": "Erro na conexão com banco"}), 500
    
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM usuarios ORDER BY id")
        usuarios = cur.fetchall()
        return jsonify([dict(user) for user in usuarios])
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
    finally:
        cur.close()
        conn.close()

@app.route("/api/usuarios", methods=["POST"])
def criar_usuario():
    """Cria um novo usuário"""
    data = request.get_json()
    
    if not data or 'nome' not in data or 'email' not in data:
        return jsonify({"erro": "Nome e email são obrigatórios"}), 400
    
    conn = get_db_connection()
    if not conn:
        return jsonify({"erro": "Erro na conexão com banco"}), 500
    
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO usuarios (nome, email, idade) 
            VALUES (%s, %s, %s) RETURNING id
        """, (data['nome'], data['email'], data.get('idade')))
        
        user_id = cur.fetchone()['id']
        conn.commit()
        
        return jsonify({"mensagem": "Usuário criado!", "id": user_id}), 201
    except psycopg2.IntegrityError:
        return jsonify({"erro": "Email já existe"}), 400
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
    finally:
        cur.close()
        conn.close()

@app.route("/api/usuarios/<int:user_id>", methods=["GET"])
def obter_usuario(user_id):
    """Obtém um usuário específico"""
    conn = get_db_connection()
    if not conn:
        return jsonify({"erro": "Erro na conexão com banco"}), 500
    
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM usuarios WHERE id = %s", (user_id,))
        usuario = cur.fetchone()
        
        if usuario:
            return jsonify(dict(usuario))
        else:
            return jsonify({"erro": "Usuário não encontrado"}), 404
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
    finally:
        cur.close()
        conn.close()

# ================== CRUD PRODUTOS ==================

@app.route("/api/produtos", methods=["GET"])
def listar_produtos():
    """Lista todos os produtos"""
    conn = get_db_connection()
    if not conn:
        return jsonify({"erro": "Erro na conexão com banco"}), 500
    
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM produtos ORDER BY id")
        produtos = cur.fetchall()
        return jsonify([dict(prod) for prod in produtos])
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
    finally:
        cur.close()
        conn.close()

@app.route("/api/produtos", methods=["POST"])
def criar_produto():
    """Cria um novo produto"""
    data = request.get_json()
    
    if not data or 'nome' not in data or 'preco' not in data:
        return jsonify({"erro": "Nome e preço são obrigatórios"}), 400
    
    conn = get_db_connection()
    if not conn:
        return jsonify({"erro": "Erro na conexão com banco"}), 500
    
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO produtos (nome, preco, categoria, estoque) 
            VALUES (%s, %s, %s, %s) RETURNING id
        """, (data['nome'], data['preco'], 
              data.get('categoria'), data.get('estoque', 0)))
        
        produto_id = cur.fetchone()['id']
        conn.commit()
        
        return jsonify({"mensagem": "Produto criado!", "id": produto_id}), 201
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
    finally:
        cur.close()
        conn.close()

# ================== ENDPOINT DE ESTATÍSTICAS ==================

@app.route("/api/stats")
def estatisticas():
    """Retorna estatísticas do sistema"""
    conn = get_db_connection()
    if not conn:
        return jsonify({"erro": "Erro na conexão com banco"}), 500
    
    try:
        cur = conn.cursor()
        
        # Total de usuários
        cur.execute("SELECT COUNT(*) as total FROM usuarios")
        total_usuarios = cur.fetchone()['total']
        
        # Total de produtos
        cur.execute("SELECT COUNT(*) as total FROM produtos")
        total_produtos = cur.fetchone()['total']
        
        # Valor total do estoque
        cur.execute("SELECT COALESCE(SUM(preco * estoque), 0) as valor_estoque FROM produtos")
        valor_estoque = cur.fetchone()['valor_estoque']
        
        return jsonify({
            "total_usuarios": total_usuarios,
            "total_produtos": total_produtos,
            "valor_total_estoque": float(valor_estoque),
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    print("Aguardando banco de dados...")
    if wait_for_db():
        print("Inicializando tabelas...")
        init_db()
        print("Iniciando aplicação Flask...")
        app.run(host="0.0.0.0", port=5000, debug=True)
    else:
        print("Não foi possível conectar ao banco de dados!")
        exit(1)