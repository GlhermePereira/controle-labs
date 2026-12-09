# 01 - Esboço da Ideia (Núcleo Mínimo da Prova)

## 1. O Problema e a Solução
- **Problema:** Poucos laboratórios para muitas turmas e falta de controle rápido no balcão do Almoxarifado para saber **qual professor está usando qual sala no momento**.
- **Solução:** Um sistema web simples rodando no **Almoxarifado**, com login de administrador e formulários CRUD para gerenciar **Salas**, **Professores** e o **Uso Atual** (quem pegou e devolveu a chave de cada sala).

---

## 2. Escopo Mínimo (100% focado no que a prova pede)
1. **Login do Almoxarifado:** Acesso restrito ao operador do balcão.
2. **CRUD de Salas:** Criar, listar, editar e excluir/inativar laboratórios (`Disponível`, `Em Uso`, `Em Manutenção`).
3. **CRUD de Professores:** Criar, listar, editar e excluir/inativar professores (sem autocadastro).
4. **CRUD de Uso Atual:** Registrar qual professor entrou na sala (pegou a chave), atualizar se necessário e encerrar o uso (devolveu a chave).

*Fora deste primeiro momento (extras só se sobrar tempo): tela pública para aluno, agendamento futuro e relatórios.*

---

## 3. Eventos Principais do App
- `login_realizado` — Almoxarifado entra no sistema.
- `sala_criada / editada / excluida` — Gestão das salas de laboratório.
- `professor_criado / editado / excluido` — Gestão dos professores cadastrados.
- `uso_iniciado` — Professor pega a chave; sala passa para `Em Uso`.
- `uso_bloqueado` — Sistema impede uso de sala já ocupada ou `Em Manutenção`.
- `uso_encerrado` — Professor devolve a chave; sala volta para `Disponível`.
