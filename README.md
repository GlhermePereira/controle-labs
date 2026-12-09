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

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py carregar_dados
python manage.py runserver
```

A aplicação estará disponível em `http://127.0.0.1:8000/entrar/`.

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
