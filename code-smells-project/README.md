# code-smells-project

API de E-commerce em Python/Flask, organizada em MVC (`config`, `models`, `views`, `controllers`,
`services`, `middlewares`).

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no
primeiro boot, já com produtos e usuários de exemplo (senhas gravadas com hash).

Variáveis de ambiente opcionais (ver `.env.example`): `SECRET_KEY`, `FLASK_DEBUG`, `HOST`, `PORT`,
`DB_PATH`, `CORS_ORIGINS`, `TOKEN_MAX_AGE_SECONDS`, `ADMIN_SEED_PASSWORD`. Nenhuma é obrigatória para
subir a aplicação.

## Credenciais de teste (só desenvolvimento)

| Papel | Email | Senha |
|---|---|---|
| admin | `admin@loja.com` | `admin123` (ou `ADMIN_SEED_PASSWORD`, se definida) |
| cliente | `joao@email.com` | `123456` |

## Autenticação

Rotas administrativas e toda rota destrutiva (`POST /admin/reset-db`, `GET /relatorios/vendas`,
`DELETE /produtos/<id>`) exigem um token de admin.

1. Fazer login:
   ```bash
   curl -X POST http://localhost:5000/login \
     -H "Content-Type: application/json" \
     -d "{\"email\": \"admin@loja.com\", \"senha\": \"admin123\"}"
   ```
   A resposta traz o token em `dados.token`.
2. Chamar a rota protegida com o token:
   ```bash
   curl http://localhost:5000/relatorios/vendas \
     -H "Authorization: Bearer <token>"
   ```

Sem token → `401`. Com token de usuário comum → `403`.

## O que mudou na auditoria de segurança

- `POST /admin/query` (executava qualquer SQL recebido do cliente) foi **removido**.
- `POST /admin/reset-db`, `GET /relatorios/vendas` e `DELETE /produtos/<id>` (toda rota `DELETE` é
  destrutiva) agora exigem autenticação de admin.
- Senhas são armazenadas com hash (`werkzeug.security`); login compara hash, nunca texto puro.
- Campo `senha` não é mais devolvido por `/usuarios` e `/usuarios/<id>`.
- `/health` não devolve mais `secret_key` nem `debug`.
- Queries passaram a ser parametrizadas (fim do SQL por concatenação).
