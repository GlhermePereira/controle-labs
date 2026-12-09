# 03 - Arquitetura e POO (Ideia Simples, Base Técnica Forte)

A estratégia aqui é manter o **domínio enxuto (3 entidades)** para explicar em 30 segundos, mas aplicar **arquitetura profissional e POO completa** para pontuar no máximo nos critérios técnicos.

---

## 1. Stack Tecnológica
- **Linguagem:** Python `3.11+`
- **Servidor Web + ORM:** Django `5.x` (Templates HTML + ORM relacional + Migrations)
- **API REST + Docs:** Django REST Framework (`DRF`) + `drf-spectacular` (Swagger OpenAPI)
- **Auth:** Sessão no Web App + JWT (`SimpleJWT`) na API
- **Banco de Dados:** SQLite (dev/prova rápida) / PostgreSQL (produção/Docker)
- **Testes & Ambiente:** `pytest` + `pytest-django`, `.env` (`python-dotenv`), `Docker`

---

## 2. Onde Entram os Conceitos de POO (Para Explicar na Banca)

| Conceito | Como é aplicado no projeto | Por que ganha ponto |
| :--- | :--- | :--- |
| **Herança** | `EntidadeBase` (abstrata) fornece `criado_em`, `atualizado_em` e `ativo` às entidades do sistema. | Evita repetição de código nos modelos. |
| **Polimorfismo** | O método `exibir_resumo()` da base é implementado pelas entidades do domínio. | Cada entidade apresenta seu resumo por meio da mesma interface. |
| **Encapsulamento** | O `status` da `Sala` não é alterado diretamente; só via métodos de domínio (`iniciar_uso()`, `encerrar_uso()`, `colocar_manutencao()`) e `@property`. | Protege o estado do objeto contra alterações inválidas. |
| **Camada de serviço** | `ServicoUso` concentra regras de uso e transações (`@transaction.atomic`) fora das telas. | Web e API reutilizam as mesmas regras de negócio. |

---

## 3. Estrutura de Pastas
```text
controle_labs/
├── config/                 # settings.py (.env), urls.py, wsgi.py
├── apps/
│   ├── core/               # EntidadeBase (herança), exceções de negócio
│   └── labs/               # App principal
│       ├── models.py       # Sala, Professor, UsoSala (POO + encapsulamento)
│       ├── servicos.py     # Regras de negócio (entrada e saída)
│       ├── forms.py        # Formulários HTML do servidor web
│       ├── views.py        # Telas CRUD e painel 24h do Almoxarifado
│       ├── urls.py         # Rotas Web
│       └── api/            # Serializadores e rotas /api/v1/
├── templates/              # HTML base, login, painel 24h e formulários CRUD
├── tests/                  # Testes pytest (regras, POO e API)
├── .env.example
├── Dockerfile
├── requirements.txt
└── manage.py
```

---

## 4. Padrões de Código
- Anotações de tipo nos métodos de domínio e serviços.
- `ErroRegraNegocio` é tratada nas telas e convertida em `400 Bad Request` na API.
- **Segurança:** Sem autocadastro; senhas com hash padrão Django; segredos fora do código via `.env`.
