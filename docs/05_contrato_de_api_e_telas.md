# 05 - Contrato de API e Telas

## 1. API REST (`/api/v1/`) — JWT + Swagger (`/api/documentacao/`)

### Autenticação
- `POST /api/v1/autenticacao/token/` — Recebe `email` e `senha`, retorna os tokens JWT (`200 OK` ou `401`).

### Salas (`/api/v1/salas/`)
| Método | Endpoint | Ação |
| :--- | :--- | :--- |
| `GET` | `/api/v1/salas/` | Lista salas (`?status=DISPONIVEL`). |
| `POST` | `/api/v1/salas/` | Cria sala (`201 Created` ou `400`). |
| `GET` | `/api/v1/salas/{id_sala}/` | Detalha uma sala (`200` ou `404`). |
| `PUT` / `PATCH` | `/api/v1/salas/{id_sala}/` | Atualiza dados da sala. |
| `DELETE` | `/api/v1/salas/{id_sala}/` | Exclui/inativa sala. |
| `POST` | `/api/v1/salas/{id_sala}/manutencao/` | Alterna entre `MANUTENCAO` e `DISPONIVEL`. |

### Professores (`/api/v1/professores/`)
- `GET`, `POST` `/api/v1/professores/`
- `GET`, `PUT`, `PATCH`, `DELETE` `/api/v1/professores/{id_professor}/`

### Uso de Salas (`/api/v1/usos/`)
| Método | Endpoint | Ação |
| :--- | :--- | :--- |
| `GET` | `/api/v1/usos/` | Lista usos (`?status_uso=EM_ANDAMENTO`). |
| `POST` | `/api/v1/usos/iniciar/` | Registra entrada (check-in) com `sala_id` e `professor_id` (`201` ou `400`). |
| `POST` | `/api/v1/usos/{id_uso}/encerrar/` | Registra saída com `observacao` opcional (`200`). |

#### Exemplo de Payload e Resposta (`POST /api/v1/usos/iniciar/`)
```json
// Request
{ "sala_id": 1, "professor_id": 4 }

// Response 201 Created
{
  "id": 12,
  "sala": { "id": 1, "codigo": "lab09", "status": "EM_USO" },
  "professor": { "id": 4, "matricula": "PROF-102", "nome": "Carlos Silva" },
  "entrada_em": "2026-12-08T19:00:00-03:00",
  "status_uso": "EM_ANDAMENTO"
}

// Erro 400 Bad Request (regra de negócio violada)
{ "erro": "A sala lab09 já está em uso no momento." }
```

---

## 2. Telas do Web App (Almoxarifado 24h)
| Rota | Tela | Função |
| :--- | :--- | :--- |
| `/entrar/` | Entrada | Acesso do operador do Almoxarifado (`email` e `senha`). |
| `/` | Painel 24h ao Vivo | Cards das salas (`Disponível`, `Em Uso — Prof.`, `Manutenção`) com botão rápido de **Iniciar Uso** e **Encerrar Uso**. |
| `/salas/` | CRUD de Salas | Listar, criar, editar e excluir/inativar salas. |
| `/professores/` | CRUD de Professores | Listar, criar, editar e excluir/inativar professores. |
| `/api/documentacao/` | Documentação da API | Interface interativa da API. |
