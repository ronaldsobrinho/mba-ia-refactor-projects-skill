# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.

## Configuração

A aplicação lê configuração de variáveis de ambiente (veja `.env.example`), todas com default igual ao comportamento original — nenhuma é obrigatória para rodar localmente:

- `SECRET_KEY` — se ausente, uma chave aleatória é gerada a cada boot.
- `FLASK_DEBUG` — `false` por padrão.
- `HOST` / `PORT` — `0.0.0.0` / `5000` por padrão.
- `DB_PATH` — `loja.db` por padrão.
- `CORS_ORIGINS` — `*` por padrão.

## Estrutura

```
app.py                  # entry point fino
src/
├── app.py              # composition root (create_app)
├── config/             # configuração por ambiente
├── database.py         # conexão por requisição, schema e seed
├── models/             # acesso a dados por domínio (produtos, usuarios, pedidos, relatorios, admin, health)
├── controllers/         # fluxo de cada caso de uso
├── views/               # rotas (Blueprints por recurso)
├── middlewares/          # error handler central
└── utils/                # constantes e validação reaproveitada
```
