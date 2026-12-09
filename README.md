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

## Demonstração da prova prática

O requisito da atividade é instalar um servidor web e implementar um formulário com operações CRUD. O sistema demonstra isso no cadastro de salas e de professores.

1. Inicie o servidor seguindo os comandos abaixo e abra `http://127.0.0.1:8000/entrar/`.
2. Entre com as credenciais iniciais e abra **Salas**.
3. Selecione **Nova sala**, preencha o formulário e salve (**Create**).
4. Localize a sala na tabela (**Read**) e escolha **Editar** para alterar um campo (**Update**).
5. Escolha **Excluir** na sala de teste e confirme que ela saiu da listagem (**Delete**).
6. Repita o fluxo em **Professores**, se houver tempo.

### Explicação técnica breve

> “O servidor WSGI Waitress recebe as requisições HTTP. O Django encaminha cada URL para uma view, que valida os dados com um `ModelForm` e persiste as alterações no SQLite usando o ORM. Os templates renderizam os formulários e a listagem. A validação impede duplicidade de códigos; as operações de escrita usam POST e proteção CSRF. Quando uma sala ou professor já tem histórico, o registro é inativado em vez de excluído, preservando a integridade dos dados.”

### Como organizar a apresentação

- **Planejamento:** apresente o objetivo, mostre o servidor iniciado e execute o ciclo criar → listar → editar → excluir.
- **Comunicação:** narre cada ação com frases curtas, explique o resultado esperado e confirme o resultado na tela.
- **Domínio:** justifique SQLite pela portabilidade, Waitress como servidor WSGI, `ModelForm`/ORM para validação e persistência, e a inativação para preservar registros relacionados.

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

Credenciais de demonstração:

| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | `administrador@fatec.sp.gov.br` | `Fatec@2026` |
| Coordenador/Operador | `operador@fatec.sp.gov.br` | `Fatec@2026` |
| Consulta/Visualizador | `consulta@fatec.sp.gov.br` | `Fatec@2026` |

## Testes

```bash
pytest -v
```

## Docker

```bash
docker build -t controle-labs .
docker run --rm -p 8000:8000 controle-labs
```