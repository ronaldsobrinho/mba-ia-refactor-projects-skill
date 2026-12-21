# Análise de Projeto — Heurísticas de Detecção (Fase 1)

Objetivo: descobrir **o que é** o projeto antes de julgá-lo. Tudo aqui é leitura; nenhum arquivo é criado, alterado ou instalado na Fase 1.

## 1. Inventário de arquivos

1. Liste os arquivos do projeto a partir da pasta atual.
2. **Ignore** sempre: `.git/`, `.claude/`, `node_modules/`, `venv/`, `.venv/`, `env/`, `__pycache__/`, `dist/`, `build/`, `target/`, `bin/`, `obj/`, `vendor/`, `instance/`, arquivos de banco (`*.db`, `*.sqlite*`), lockfiles e binários.
3. **Arquivos-fonte** = arquivos com a extensão da linguagem principal (ver seção 2), incluindo `__init__.py`, seeds e scripts auxiliares. Conte-os um a um e some as linhas (`wc -l` ou leitura). Esse é o número reportado em `Source files` — ele precisa bater com a realidade.

## 2. Linguagem

Decida pela combinação **manifesto + extensão dominante**:

| Sinal | Linguagem |
|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile`, `setup.py`; maioria `.py` | Python |
| `package.json`; maioria `.js`/`.mjs`/`.cjs` | JavaScript (Node.js) |
| `package.json` + `tsconfig.json`; maioria `.ts` | TypeScript (Node.js) |
| `pom.xml`, `build.gradle`; `.java`/`.kt` | Java / Kotlin |
| `*.csproj`, `*.sln`; `.cs` | C# (.NET) |
| `go.mod`; `.go` | Go |
| `composer.json`; `.php` | PHP |
| `Gemfile`; `.rb` | Ruby |

Se houver mais de uma, a principal é a do manifesto na raiz e a do entry point.

## 3. Framework e versão

Leia o manifesto e confirme pelo código (imports e criação da aplicação):

| Manifesto contém | Confirmação no código | Framework |
|---|---|---|
| `flask` | `Flask(__name__)`, `Blueprint`, `@app.route` | Flask |
| `fastapi` | `FastAPI()`, `@app.get` | FastAPI |
| `django` | `settings.py`, `urls.py`, `manage.py` | Django |
| `express` | `require('express')` / `import express`, `app.get/post` | Express |
| `@nestjs/core` | decorators `@Controller` | NestJS |
| `fastify`, `koa`, `hapi` | criação do servidor correspondente | Fastify / Koa / Hapi |
| `spring-boot` | `@RestController` | Spring Boot |
| `Microsoft.AspNetCore` | `[ApiController]`, `MapGet` | ASP.NET Core |

Reporte a versão **exatamente como está no manifesto** (ex.: `Flask 3.1.1`, `Express ^4.18.2`). Se não houver versão fixada, escreva `(versão não fixada)`.

`Dependencies`: liste as demais dependências de runtime do manifesto (sem o framework).

## 4. Banco de dados e tabelas

| Sinal | Banco / acesso |
|---|---|
| `import sqlite3`, `sqlite3.connect`, `require('sqlite3')`, URI `sqlite:///` | SQLite (SQL cru ou ORM) |
| `flask_sqlalchemy`, `sqlalchemy`, `db.Model` | SQLAlchemy (ORM) |
| `psycopg`, `pg`, `postgres://` | PostgreSQL |
| `mysql`, `pymysql`, `mysql2` | MySQL |
| `mongoose`, `pymongo` | MongoDB |
| `prisma`, `sequelize`, `typeorm` | ORM Node correspondente |

`:memory:` indica banco em memória (dados somem a cada boot). Tabelas: procure `CREATE TABLE`, `__tablename__`, nomes de classes de modelo ORM, `define(`/`model(` do ORM.

## 5. Domínio

Deduza o domínio pelos **substantivos** em rotas, tabelas e modelos, e descreva em uma linha com as entidades principais:

- `produtos`, `pedidos`, `carrinho`, `checkout` → E-commerce
- `courses`, `enrollments`, `students` + `payments`/`checkout` → LMS (plataforma de cursos) com checkout
- `tasks`, `categories`, `due_date`, `priority` → Task Manager
- `accounts`, `transactions` → Financeiro

Use o README do projeto como confirmação, nunca como única fonte.

## 6. Arquitetura atual

Classifique pela distribuição de responsabilidades, não pelos nomes das pastas:

| Situação observada | Classificação |
|---|---|
| Poucos arquivos na raiz; rotas, SQL e regras misturados | Monolítica — sem separação de camadas |
| Uma classe/arquivo com conexão + schema + rotas + regras | Monolítica — God Class |
| Pastas `models/`, `routes/`, `services/`, `utils/`, mas regras e queries dentro das rotas | Camadas parciais — separação só de pastas |
| Rotas finas → controllers → models/services, config isolada | MVC / em camadas |

Aponte também o que existe e não é usado (ex.: serviço nunca chamado, helper duplicado na rota) — isso é sinal de camadas só nominais.

## 7. Mapa de endpoints (obrigatório)

Liste **todas** as rotas: método, caminho, função que atende e arquivo:linha. Fontes:

- Flask: `@app.route`, `@bp.route`, `app.add_url_rule`, `register_blueprint` (prefixos).
- Express: `app.get/post/put/patch/delete`, `router.*`, `app.use('/prefixo', router)`.
- Outros: decorators/attributes de rota do framework.

Anote também: **porta** (onde está definida), **comando de start** (README, `scripts.start`, `if __name__ == "__main__"`), **passos prévios** (ex.: rodar seed) e **corpo das requisições** (campos lidos do JSON). Esse mapa é o contrato que a Fase 3 precisa preservar e validar.

## 8. Resumo impresso (formato obrigatório)

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem>
Framework:     <framework e versão do manifesto>
Dependencies:  <demais dependências>
Domain:        <domínio — entidades principais>
Architecture:  <classificação — uma frase do porquê>
Source files:  <N> files analyzed (~<linhas> lines)
DB tables:     <tabelas> (<banco>)
Entry point:   <arquivo> — start: <comando> — port: <porta>
Endpoints:     <N> routes
  <MÉTODO> <caminho>  → <arquivo:linha>
  ...
================================
```
