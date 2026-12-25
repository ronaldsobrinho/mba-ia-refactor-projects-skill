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

Variáveis de ambiente opcionais (ver `.env.example`); sem elas a aplicação sobe com os mesmos defaults de desenvolvimento:

| Variável | Uso | Default |
|---|---|---|
| `PORT` | Porta do servidor | `3000` |
| `DB_USER`, `DB_PASS` | Credenciais do banco (não usadas pelo SQLite em memória, reservadas para outro ambiente) | vazio |
| `PAYMENT_GATEWAY_KEY` | Chave do gateway de pagamento | vazio |
| `SMTP_USER` | Usuário de envio de e-mail | vazio |
| `SECRET_KEY` | Chave de assinatura dos tokens de autenticação | aleatória a cada boot |
| `TOKEN_TTL_MS` | Validade do token em milissegundos | `3600000` (1h) |
| `ADMIN_SEED_PASSWORD` | Senha do usuário admin de teste criado no seed | `admin123` |

## Autenticação e credenciais de teste

`GET /api/admin/financial-report` e `DELETE /api/users/:id` exigem um token de administrador.

Credenciais de teste criadas pelo seed (**só para desenvolvimento**):

| Papel | E-mail | Senha |
|---|---|---|
| admin | `admin@fullcycle.com.br` | `admin123` (ou o valor de `ADMIN_SEED_PASSWORD`) |
| user  | `leonan@fullcycle.com.br` | `123` |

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
