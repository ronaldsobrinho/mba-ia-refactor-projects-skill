# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.

## Configuração

Variáveis de ambiente (ver `.env.example`). Nenhuma é obrigatória para a aplicação subir:

| Variável | Uso | Default |
|---|---|---|
| `PORT` | Porta do servidor | `3000` |
| `DB_USER`, `DB_PASS` | Credenciais do banco (não usadas pelo SQLite em memória, reservadas para outro ambiente) | vazio |
| `PAYMENT_GATEWAY_KEY` | Chave do gateway de pagamento | vazio |
| `SMTP_USER` | Usuário de envio de e-mail | vazio |
| `SECRET_KEY` | Chave de assinatura dos tokens de autenticação | aleatória a cada boot |
| `TOKEN_TTL_MS` | Validade do token em milissegundos | `3600000` (1h) |
| `ADMIN_SEED_PASSWORD` | Senha do usuário admin de teste | nenhum (aleatória) |
| `USER_SEED_PASSWORD` | Senha do usuário comum de teste | nenhum (aleatória) |

## Autenticação e credenciais de teste

| Nível | Rotas |
|---|---|
| Público | `POST /api/login`, `POST /api/checkout` (usuário já existente precisa informar a senha correta) |
| Admin | `GET /api/admin/financial-report`, `DELETE /api/users/:id` |

Credenciais de teste (**só para desenvolvimento**).

Defina as senhas de teste **antes do primeiro boot**. Sem elas a aplicação sobe, mas as contas do seed recebem uma senha aleatória e ninguém consegue entrar.

```powershell
$env:ADMIN_SEED_PASSWORD = "admin123"
$env:USER_SEED_PASSWORD = "123"
```

```bash
export ADMIN_SEED_PASSWORD=admin123 USER_SEED_PASSWORD=123
```


| Papel | E-mail | Senha |
|---|---|---|
| admin | `admin@fullcycle.com.br` | o valor de `ADMIN_SEED_PASSWORD` |
| user  | `leonan@fullcycle.com.br` | o valor de `USER_SEED_PASSWORD` |

Para obter o token:

```bash
curl -X POST http://localhost:3000/api/login \
  -H "Content-Type: application/json" \
  -d '{"eml":"admin@fullcycle.com.br","pwd":"admin123"}'
```

A resposta é `{"msg":"Sucesso","token":"<token>"}`. Envie o token nas rotas protegidas:

```bash
curl http://localhost:3000/api/admin/financial-report \
  -H "Authorization: Bearer <token>"
```
