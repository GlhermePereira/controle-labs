# Controle de Salas — Almoxarifado Fatec Praia Grande

Aplicação web para controlar em tempo real a entrega e devolução de chaves dos laboratórios da Fatec Praia Grande.

## Recursos

- Login exclusivo do operador do Almoxarifado
- Painel ao vivo das salas
- Cadastro e manutenção de salas
- Cadastro e manutenção de professores
- Registro de entrada e saída de uso
- Regras de ocupação e manutenção
- API REST com autenticação JWT
- Documentação Swagger

## Executar localmente

Requisitos: Python 3.11 ou superior. O projeto usa SQLite no arquivo `db.sqlite3`; não é necessário instalar ou configurar um serviço de banco de dados.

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

```bash
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py carregar_dados
.\.venv\Scripts\python.exe manage.py collectstatic --noinput
.\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8000 config.wsgi:application
```

Waitress é um servidor WSGI multiplataforma; WhiteNoise entrega os arquivos estáticos sem exigir Nginx. A aplicação estará disponível em `http://127.0.0.1:8000/entrar/`.

Credenciais iniciais:

- E-mail: `almoxarifado@fatec.sp.gov.br`
- Senha: `fatec2026`

## Testes

```bash
pytest -v
```

## Docker

```bash
docker build -t controle-labs .
docker run --rm -p 8000:8000 controle-labs
```

A imagem também sobe com Waitress e serve os arquivos estáticos pelo WhiteNoise.
