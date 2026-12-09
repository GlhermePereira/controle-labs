# Controle de Salas de Laboratório (Almoxarifado 24h)

Sistema Web + API REST em **Python (Django + DRF)** para controlar em tempo real qual professor está usando cada sala de laboratório, aplicando **POO (herança, polimorfismo e encapsulamento)** e banco relacional.

---

## Pré-requisitos
- **Python 3.11+**
- **pip** e **venv**
- *(Opcional)* **Docker**

---

## Instalação e Execução Rápida

### 1. Criar e ativar o ambiente virtual (`venv`)
```bash
python3 -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\Activate.ps1     # Windows PowerShell
```

### 2. Instalar dependências
```bash
pip install -r requirements.txt
```

### 3. Configurar variáveis de ambiente
```bash
cp .env.example .env
```
Exemplo de `.env.example`:
```env
DEBUG=True
SECRET_KEY=chave-segura-desenvolvimento
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

### 4. Criar banco e operador inicial
```bash
python manage.py migrate
python manage.py carregar_dados
```

### 5. Subir o servidor web
```bash
python manage.py runserver
```
Acesse:
- **Painel 24h (Web):** `http://127.0.0.1:8000/entrar/`
- **Documentação da API:** `http://127.0.0.1:8000/api/documentacao/`

---

## Rodar Testes Automatizados
```bash
pytest -v
```
