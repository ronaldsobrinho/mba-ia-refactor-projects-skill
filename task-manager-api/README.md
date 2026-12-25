# task-manager-api

API de Task Manager em Python/Flask, organizada em camadas MVC: `config/`, `models/`, `routes/` (views), `controllers/`, `services/` e `middlewares/`.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

## Configuração

Todas as variáveis são opcionais — sem nenhuma delas a aplicação sobe com o mesmo comportamento de desenvolvimento de sempre (porta 5000, SQLite local, CORS liberado, debug desligado). Veja `.env.example` para a lista completa (`SECRET_KEY`, `FLASK_DEBUG`, `HOST`, `PORT`, `DATABASE_URL`, `CORS_ORIGINS`, `TOKEN_MAX_AGE`, `EMAIL_*`, `ADMIN_SEED_PASSWORD`).

## Autenticação

O login (`POST /login`) devolve um token assinado e com expiração (`TOKEN_MAX_AGE`, 24h por padrão). Envie-o nas rotas protegidas como `Authorization: Bearer <token>`.

**Credenciais de teste (só para desenvolvimento, criadas pelo `seed.py`):**

| Papel | Email | Senha |
|---|---|---|
| admin | `joao@email.com` | `1234` (ou o valor de `ADMIN_SEED_PASSWORD`) |
| user | `maria@email.com` | `abcd` |
| manager | `pedro@email.com` | `pass` |

Exemplo de login e chamada a uma rota de admin:

```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"email": "joao@email.com", "password": "1234"}'
# -> {"message": "...", "token": "...", "user": {...}}

curl http://localhost:5000/reports/summary \
  -H "Authorization: Bearer <token recebido acima>"
```

### Rotas protegidas

- **Somente admin:** `DELETE /users/<id>`, `DELETE /tasks/<id>`, `DELETE /categories/<id>`, `GET /reports/summary`, `GET /reports/user/<id>`. Toda rota `DELETE` da API exige admin, sem exceção. Sem token → 401; com token de um usuário que não é admin → 403.
- **Próprio usuário ou admin:** `PUT /users/<id>`. Sem token → 401; com token de outro usuário comum → 403. Os campos `role` e `active` só são alterados quando quem chama é admin; para os demais, o valor atual é mantido mesmo que o campo seja enviado.
- **Papel na criação de usuário (`POST /users`):** o campo `role` só é aplicado quando quem chama é um admin autenticado; sem autenticação (ou autenticado como não-admin), o usuário criado é sempre `role: "user"`, mesmo que outro valor seja enviado no corpo.

As demais rotas (leitura e criação/atualização de tasks e categories, leitura de usuários, etc.) continuam públicas, como no projeto original.

### Notificação por e-mail

`NotificationService` é chamado ao criar uma task com `user_id`, mas só abre uma conexão SMTP de verdade se `EMAIL_USER`/`EMAIL_PASSWORD` estiverem configurados no ambiente. Sem essas variáveis (o padrão), ele apenas registra a notificação no log — nenhuma conexão de rede é tentada.
