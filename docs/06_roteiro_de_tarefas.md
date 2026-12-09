# 06 - Roteiro de Tarefas (Backlog)

Ordem sequencial para implementar uma etapa por vez sem perder o controle do projeto:

1. **Setup do Projeto:** Criar estrutura de pastas, `requirements.txt`, `.env.example`, `pytest.ini` e `config/settings.py`.
2. **Módulo `core` (base de domínio):** Criar `EntidadeBase` (herança) e `ErroRegraNegocio`.
3. **Models e Migrations (`apps/labs/models.py`):** Criar `Operador`, `Sala`, `Professor` e `UsoSala` com encapsulamento (`iniciar_uso()`, `encerrar_uso()`) e polimorfismo (`exibir_resumo()`), depois rodar `makemigrations` e `migrate`.
4. **Camada de serviços (`apps/labs/servicos.py`):** Implementar regras `RN01`–`RN06` (bloquear sala ocupada/manutenção e professor em duas salas).
5. **Login e Painel 24h Web:** Criar tela de login, painel ao vivo das salas com botões rápidos de **Iniciar Uso** e **Encerrar Uso**.
6. **CRUD Web (Salas e Professores):** Criar formulários HTML e telas de listar, criar, editar e excluir/inativar.
7. **API REST + documentação:** Criar serializadores, visões de API, autenticação JWT e rota `/api/documentacao/`.
8. **Testes Automatizados (`pytest`):** Testar regras de negócio, POO/encapsulamento, formulários Web e endpoints da API.
9. **Docker (Opcional/Bônus):** Criar `Dockerfile` para rodar o sistema isolado.
