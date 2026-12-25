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

Todas as variáveis são opcionais — sem nenhuma delas a aplicação sobe com os padrões de desenvolvimento (porta 5000, SQLite local, debug desligado). Veja `.env.example` para a lista completa (`SECRET_KEY`, `FLASK_DEBUG`, `HOST`, `PORT`, `DATABASE_URL`, `CORS_ORIGINS`, `TOKEN_MAX_AGE`, `EMAIL_*`, `ADMIN_SEED_PASSWORD`, `USER_SEED_PASSWORD`). As variáveis são lidas do ambiente do processo.

O CORS aceita por padrão apenas `localhost` e `127.0.0.1` nas portas 3000 e 5173. Para liberar outras origens, defina `CORS_ORIGINS` com a lista separada por vírgula.

## Autenticação

O login (`POST /login`) devolve um token assinado e com expiração (`TOKEN_MAX_AGE`, 24h por padrão). Envie-o nas rotas protegidas como `Authorization: Bearer <token>`.

**Credenciais de teste (só para desenvolvimento).** Defina as senhas de teste **antes de rodar o `seed.py`**. Sem elas a aplicação sobe, mas as contas do seed recebem uma senha aleatória e ninguém consegue entrar.

```powershell
$env:ADMIN_SEED_PASSWORD = "1234"
$env:USER_SEED_PASSWORD = "abcd"
```

```bash
export ADMIN_SEED_PASSWORD=1234 USER_SEED_PASSWORD=abcd
```

| Papel | Email | Senha |
|---|---|---|
| admin | `joao@email.com` | o valor de `ADMIN_SEED_PASSWORD` |
| user | `maria@email.com` | o valor de `USER_SEED_PASSWORD` |
| manager | `pedro@email.com` | o valor de `USER_SEED_PASSWORD` |

Exemplo de login e chamada a uma rota de admin:

```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"email": "joao@email.com", "password": "1234"}'
# -> {"message": "...", "token": "...", "user": {...}}

curl http://localhost:5000/reports/summary \
  -H "Authorization: Bearer <token recebido acima>"
```

### Nível de acesso das rotas

| Nível | Rotas |
|---|---|
| Público | `GET /`, `GET /health`, `POST /login`, `POST /users`, `GET /categories` |
| Próprio usuário ou admin | `GET/PUT /users/<id>`, `GET /users/<id>/tasks`, `GET/POST /tasks`, `GET/PUT /tasks/<id>`, `GET /tasks/search`, `GET /tasks/stats` |
| Admin | `GET /users`, `POST /categories`, `PUT /categories/<id>`, `GET /reports/summary`, `GET /reports/user/<id>` e todo `DELETE` |

Sem token → 401; sem permissão → 403. Token de conta desativada também responde 401. Nas rotas de task, quem não é admin vê, busca e conta só as próprias, e não cria nem repassa task em nome de outro. Os campos `role` e `active` só são alterados por admin.

### Validação de entrada

Corpo que não é um objeto JSON, JSON malformado ou campo com tipo errado respondem 400 com `{"error": "..."}`. A cor de categoria usa o formato `#RGB` ou `#RRGGBB`. E-mail repetido responde 409. O parâmetro `q` de `/tasks/search` aceita até 49.998 bytes; acima disso, 400. Se o usuário ou a categoria de uma task forem excluídos enquanto ela é gravada, a resposta é 404.

Tamanhos máximos (acima disso, 400): título de task 200; nome de usuário e de categoria 100; e-mail 150; descrição de categoria 300; tags 500 (somadas, contando as vírgulas).

### Notificação por e-mail

`NotificationService` é chamado ao criar uma task com `user_id` e ao reatribuir uma task a outro usuário, mas só abre uma conexão SMTP de verdade se `EMAIL_USER`/`EMAIL_PASSWORD` estiverem configurados no ambiente. Sem essas variáveis (o padrão), ele apenas registra a notificação no log — nenhuma conexão de rede é tentada.
