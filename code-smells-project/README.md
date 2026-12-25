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

Variáveis de ambiente opcionais (ver `.env.example`): `SECRET_KEY`, `FLASK_DEBUG`, `APP_ENV`, `LOG_LEVEL`,
`HOST`, `PORT`, `DB_PATH`, `CORS_ORIGINS`, `TOKEN_MAX_AGE_SECONDS`, `ADMIN_SEED_PASSWORD`,
`USER_SEED_PASSWORD`. Nenhuma é obrigatória para subir a aplicação.

- `APP_ENV` é o valor de `ambiente` em `/health` (padrão `producao`).
- `CORS_ORIGINS` é uma lista separada por vírgula. O padrão libera só as origens locais de desenvolvimento
  (`localhost` e `127.0.0.1`, portas 3000 e 5173).

## Credenciais de teste (só desenvolvimento)

Defina as senhas de teste **antes do primeiro boot**. Sem elas a aplicação sobe, mas as contas do seed recebem uma senha aleatória e ninguém consegue entrar.

```powershell
$env:ADMIN_SEED_PASSWORD = "admin123"
$env:USER_SEED_PASSWORD = "123456"
```

```bash
export ADMIN_SEED_PASSWORD=admin123 USER_SEED_PASSWORD=123456
```

| Papel | Email | Senha |
|---|---|---|
| admin | `admin@loja.com` | o valor de `ADMIN_SEED_PASSWORD` |
| cliente | `joao@email.com`, `maria@email.com` | o valor de `USER_SEED_PASSWORD` |

Se o `loja.db` já existir, apague-o para o seed rodar de novo.

## Autenticação

Toda rota exige token, salvo as públicas.

| Nível | Rotas |
|---|---|
| Público | `GET /`, `GET /health`, `POST /login`, `POST /usuarios`, `GET /produtos`, `GET /produtos/busca`, `GET /produtos/<id>` |
| Próprio usuário ou admin | `GET /usuarios/<id>`, `POST /pedidos`, `GET /pedidos/usuario/<id>` |
| Admin | `POST /produtos`, `PUT /produtos/<id>`, `DELETE /produtos/<id>`, `GET /usuarios`, `GET /pedidos`, `PUT /pedidos/<id>/status`, `GET /relatorios/vendas`, `POST /admin/reset-db` |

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

Sem token → `401`. Sem permissão para a rota ou o recurso → `403`.

## Validação de entrada

Entrada com tipo errado, corpo que não é objeto JSON ou número fora da faixa responde `400`.

- `nome`, `descricao`, `email` e `senha` precisam ser texto; o cadastro exige e-mail no formato `a@b.c`.
- `preco` é um número finito e `estoque`, `quantidade`, `produto_id` e `usuario_id` são inteiros
  (número enviado como texto, como `"12.5"`, responde `400`). Os filtros `preco_min` e `preco_max` da busca
  continuam vindo pela query string.
- `POST /usuarios` com um e-mail já cadastrado responde `400` (`{"erro": "Email já cadastrado"}`). A comparação
  é exata, como no login.
- `GET /produtos/busca` aceita `q` com até 1000 caracteres; acima disso responde `400`.
- `POST /pedidos` para um usuário inexistente responde `400`.
- `PUT /pedidos/<id>/status` de um pedido inexistente responde `404`.

## O que mudou na auditoria de segurança

- `POST /admin/query` (executava qualquer SQL recebido do cliente) foi **removido**.
- Cada rota tem um nível de acesso (tabela acima).
- Nenhuma senha fica no código: o seed lê as senhas do ambiente.
- Senhas são armazenadas com hash (`werkzeug.security`); login compara hash, nunca texto puro.
- Campo `senha` não é mais devolvido por `/usuarios` e `/usuarios/<id>`.
- `/health` não devolve mais `secret_key` nem `debug`.
- Queries passaram a ser parametrizadas (fim do SQL por concatenação).
