# Controle de Salas de Laboratório (Almoxarifado 24h)

Sistema Web + API REST em **Python (Django + DRF)** para controlar em tempo real qual professor está usando cada sala de laboratório, aplicando **POO (herança, polimorfismo e encapsulamento)** e banco relacional.

---

## Pré-requisitos
- **Python 3.11+**
- **pip** e **venv**
- *(Opcional)* **Docker**

---

## Instalação e execução

O SQLite já é configurado no arquivo `db.sqlite3`; não é preciso instalar um serviço de banco de dados. Waitress fornece um servidor WSGI multiplataforma e WhiteNoise entrega os arquivos estáticos.

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py carregar_dados
python manage.py collectstatic --noinput
waitress-serve --listen=127.0.0.1:8000 config.wsgi:application
```

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py carregar_dados
.\.venv\Scripts\python.exe manage.py collectstatic --noinput
.\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8000 config.wsgi:application
```

Acesse:
- **Painel 24h (Web):** `http://127.0.0.1:8000/entrar/`
- **Documentação da API:** `http://127.0.0.1:8000/api/documentacao/`

---

## Rodar Testes Automatizados
```bash
pytest -v
```
