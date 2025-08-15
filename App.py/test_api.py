import requests
import json

BASE_URL = "http://localhost:5000"

def test_connection():
    """Testa a conexão básica"""
    print("🔍 Testando conexão...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Resposta: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    print("-" * 50)

def test_create_users():
    """Cria usuários de teste"""
    print("👥 Criando usuários...")
    usuarios = [
        {"nome": "João Silva", "email": "joao@email.com", "idade": 30},
        {"nome": "Maria Santos", "email": "maria@email.com", "idade": 25},
        {"nome": "Pedro Costa", "email": "pedro@email.com", "idade": 35}
    ]
    
    for usuario in usuarios:
        response = requests.post(f"{BASE_URL}/api/usuarios", json=usuario)
        print(f"Criando {usuario['nome']}: Status {response.status_code}")
        if response.status_code == 201:
            print(f"✅ {response.json()}")
        else:
            print(f"❌ {response.json()}")
    print("-" * 50)

def test_create_products():
    """Cria produtos de teste"""
    print("📦 Criando produtos...")
    produtos = [
        {"nome": "Notebook Dell", "preco": 2500.00, "categoria": "Eletrônicos", "estoque": 10},
        {"nome": "Mouse Wireless", "preco": 45.90, "categoria": "Acessórios", "estoque": 50},
        {"nome": "Teclado Mecânico", "preco": 189.99, "categoria": "Acessórios", "estoque": 25}
    ]
    
    for produto in produtos:
        response = requests.post(f"{BASE_URL}/api/produtos", json=produto)
        print(f"Criando {produto['nome']}: Status {response.status_code}")
        if response.status_code == 201:
            print(f"✅ {response.json()}")
        else:
            print(f"❌ {response.json()}")
    print("-" * 50)

def test_list_data():
    """Lista todos os dados"""
    print("📋 Listando usuários...")
    response = requests.get(f"{BASE_URL}/api/usuarios")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        users = response.json()
        for user in users:
            print(f"👤 {user['nome']} ({user['email']}) - {user['idade']} anos")
    print("-" * 30)
    
    print("📋 Listando produtos...")
    response = requests.get(f"{BASE_URL}/api/produtos")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        produtos = response.json()
        for produto in produtos:
            print(f"📦 {produto['nome']} - R$ {produto['preco']} (Estoque: {produto['estoque']})")
    print("-" * 50)

def test_statistics():
    """Testa endpoint de estatísticas"""
    print("📊 Buscando estatísticas...")
    response = requests.get(f"{BASE_URL}/api/stats")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        stats = response.json()
        print(f"👥 Total de usuários: {stats['total_usuarios']}")
        print(f"📦 Total de produtos: {stats['total_produtos']}")
        print(f"💰 Valor total do estoque: R$ {stats['valor_total_estoque']:.2f}")
    print("-" * 50)

def main():
    """Executa todos os testes"""
    print("🚀 Iniciando testes da API...\n")
    
    try:
        test_connection()
        test_create_users()
        test_create_products()
        test_list_data()
        test_statistics()
        print("✅ Todos os testes concluídos!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Erro: Não foi possível conectar à API.")
        print("Certifique-se de que o Docker está rodando: docker-compose up")
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")

if __name__ == "__main__":
    main()