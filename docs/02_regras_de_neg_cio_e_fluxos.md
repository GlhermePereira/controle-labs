# 02 - Regras de Negócio e Fluxos (Núcleo Mínimo)

## 1. Regras de Negócio (RN)
- **RN01 — Acesso Único do Almoxarifado:** Apenas o operador autenticado do Almoxarifado acessa o sistema e gerencia salas, professores e usos.
- **RN02 — Código Único:** Não permitir duas salas com o mesmo código (`LAB-01`) nem dois professores com a mesma matrícula ou e-mail.
- **RN03 — Preservar Histórico:** Sala ou professor que já tenha registro de uso é marcado como `Inativo` em vez de ser apagado definitivamente.
- **RN04 — Bloqueio de Sala Ocupada ou em Manutenção:** Só é possível iniciar um uso se a sala estiver `Disponível`.
- **RN05 — Um Professor por Sala por Vez:** Um professor não pode ficar com duas salas `Em Uso` ao mesmo tempo.
- **RN06 — Entrada e Saída Automáticas:** Ao registrar o início do uso (entrega da chave), a sala muda para `Em Uso`; ao encerrar (devolução da chave), volta para `Disponível`.

---

## 2. Estados da Sala
```mermaid
stateDiagram-v2
    [*] --> Disponivel
    Disponivel --> EmUso : Iniciar uso (chave entregue)
    EmUso --> Disponivel : Encerrar uso (chave devolvida)
    Disponivel --> EmManutencao : Marcar manutenção
    EmManutencao --> Disponivel : Liberar sala
```

---

## 3. Fluxo Principal (Balcão do Almoxarifado)
1. **Login:** Operador do Almoxarifado entra no sistema.
2. **Cadastros:** Mantém as listas de **Salas** e **Professores** atualizadas via formulários CRUD.
3. **Entrada (Iniciar Uso):** Seleciona uma sala `Disponível` e um professor ativo → sistema valida RN04/RN05 → registra hora de entrada e muda sala para `Em Uso`.
4. **Saída (Encerrar Uso):** Clica em encerrar no uso ativo → sistema registra hora de saída e volta a sala para `Disponível`.
