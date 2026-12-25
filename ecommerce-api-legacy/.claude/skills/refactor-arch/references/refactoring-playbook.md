# Playbook de Refatoração (Fase 3)

Transformações concretas para cada anti-pattern do catálogo. Cada padrão tem o antes e o depois; os exemplos estão em Python/Flask e Node.js/Express, e a mesma ideia vale para outras stacks.

| Playbook | Corrige |
|---|---|
| PB-01 Extrair configuração para o ambiente | AP-01, AP-10 |
| PB-02 Queries parametrizadas | AP-02 |
| PB-03 Quebrar God Class em camadas | AP-03 |
| PB-04 Hash de senha forte | AP-04 |
| PB-05 Remover dados sensíveis de respostas e logs | AP-05, AP-21 |
| PB-06 Mover regra de negócio para controller/service/model | AP-07, AP-13 |
| PB-07 Injeção de dependência e conexão por requisição | AP-08, AP-09 |
| PB-08 Error handler centralizado e middlewares configurados | AP-15, AP-18 |
| PB-09 Eliminar N+1 com JOIN / eager loading / GROUP BY | AP-12 |
| PB-10 Transação para escritas em várias etapas | AP-11 |
| PB-11 Substituir API deprecated | AP-16 |
| PB-12 Constantes nomeadas, validação única e limpeza | AP-14, AP-19, AP-20, AP-22 |
| PB-13 Callbacks → async/await | AP-17 |
| PB-14 Remover execução livre e exigir autenticação de admin | AP-06 |

---

## PB-01 — Extrair configuração para o ambiente

**Antes (Python)**
```python
app = Flask(__name__)
app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
app.config["DEBUG"] = True
...
app.run(host="0.0.0.0", port=5000, debug=True)
```
**Depois (Python)**
```python
# src/config/settings.py
import os, secrets

class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5000"))
    DB_PATH = os.environ.get("DB_PATH", "loja.db")

# app.py
app = create_app(Settings)
app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
```
**Antes (Node)**
```js
const config = { dbPass: "senha_super_secreta_prod_123", paymentGatewayKey: "pk_live_1234567890abcdef", port: 3000 };
```
**Depois (Node)**
```js
// src/config/settings.js
module.exports = Object.freeze({
  port: Number(process.env.PORT) || 3000,
  dbUser: process.env.DB_USER || '',
  dbPass: process.env.DB_PASS || '',
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
  smtpUser: process.env.SMTP_USER || '',
});
```

## PB-02 — Queries parametrizadas

**Antes (Python)**
```python
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'")
query += " AND (nome LIKE '%" + termo + "%')"
```
**Depois (Python)**
```python
cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
conditions.append("(nome LIKE ? OR descricao LIKE ?)")
params.extend([f"%{termo}%", f"%{termo}%"])
cursor.execute("SELECT * FROM produtos WHERE " + " AND ".join(conditions), params)  # só nomes fixos entram no SQL
```
**Antes (Node)**
```js
db.all(`SELECT * FROM users WHERE email = '${email}'`, cb);
```
**Depois (Node)**
```js
db.all('SELECT * FROM users WHERE email = ?', [email], cb);
```

## PB-03 — Quebrar God Class em camadas

**Antes (Node)**
```js
class AppManager {
  constructor() { this.db = new sqlite3.Database(':memory:'); }
  initDb() { /* CREATE TABLE ... INSERT seed ... */ }
  setupRoutes(app) {
    app.post('/api/checkout', (req, res) => { /* validação + SQL + pagamento + auditoria */ });
    app.get('/api/admin/financial-report', (req, res) => { /* SQL aninhado + agregação */ });
  }
}
```
**Depois (Node)**
```js
// src/database.js        → createDatabase(): conexão + schema + seed
// src/models/courseModel.js
class CourseModel { constructor(db) { this.db = db; }
  findActiveById(id) { return this.db.get('SELECT * FROM courses WHERE id = ? AND active = 1', [id]); } }
// src/services/checkoutService.js → regra do checkout (usuário, pagamento, matrícula, auditoria)
// src/controllers/checkoutController.js
const checkout = (service) => async (req, res) => {
  const result = await service.checkout(req.body);
  res.status(200).json({ msg: 'Sucesso', enrollment_id: result.enrollmentId });
};
// src/views/checkoutRoutes.js
router.post('/api/checkout', asyncHandler(checkout(checkoutService)));
// src/app.js → monta db, models, services, controllers e rotas
```
**Antes (Python)** — `models.py` com produtos, usuários, pedidos e relatório (~300 linhas) e `app.py` com rotas + SQL.
**Depois (Python)** — `src/models/produto_model.py`, `usuario_model.py`, `pedido_model.py`, `relatorio_model.py`; `src/controllers/<recurso>_controller.py`; `src/views/<recurso>_routes.py` (um Blueprint por recurso); `src/app.py` registra tudo.

## PB-04 — Hash de senha forte

**Antes (Python)**
```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
cursor.execute("INSERT INTO usuarios (..., senha) VALUES (?, ...)", (senha, ...))  # texto puro
```
**Depois (Python)** — `werkzeug` já vem com o Flask
```python
from werkzeug.security import generate_password_hash, check_password_hash

self.password = generate_password_hash(pwd)
def check_password(self, pwd): return check_password_hash(self.password, pwd)
# login: buscar por email (query parametrizada) e conferir com check_password_hash; nunca comparar senha no SQL
```
**Antes (Node)**
```js
function badCrypto(pwd) { let h = ''; for (let i = 0; i < 10000; i++) h += Buffer.from(pwd).toString('base64').substring(0, 2); return h.substring(0, 10); }
let hash = badCrypto(p || "123456");
```
**Depois (Node)**
```js
const crypto = require('crypto');
function hashPassword(password) {
  const salt = crypto.randomBytes(16).toString('hex');
  return `${salt}:${crypto.scryptSync(password, salt, 64).toString('hex')}`;
}
function verifyPassword(password, stored) {
  const [salt, hash] = stored.split(':');
  return crypto.timingSafeEqual(Buffer.from(hash, 'hex'), crypto.scryptSync(password, salt, 64));
}
// senha ausente é erro de validação (400) — nunca senha padrão
```
Seeds passam a gravar o hash, com a senha lida do ambiente (ver `mvc-guidelines.md`, seção 4).

**Nunca senha padrão.** Apague todo `senha or "..."`, `password || "..."`, parâmetro com valor padrão de senha e literal de senha no seed ou na config. O seed lê a senha do ambiente e, sem ela, usa um valor aleatório. Onde a requisição cria ou autentica um usuário, senha ausente ou vazia responde 400 no formato de erro do projeto. Se o endpoint também atende um usuário já existente (ex.: checkout), a senha informada é conferida contra o hash antes de agir em nome dele (401 se não conferir).

## PB-05 — Remover dados sensíveis de respostas e logs

**Antes**
```python
def to_dict(self):
    return {'id': self.id, 'email': self.email, 'password': self.password}
return jsonify({"status": "ok", "secret_key": "minha-chave-super-secreta-123", "db_path": "loja.db"})
print("Login bem-sucedido: " + email)
```
```js
console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`);
```
**Depois**
```python
def to_dict(self):
    return {'id': self.id, 'email': self.email}          # nunca senha/hash
return jsonify({"status": "ok", "database": "connected", "counts": counts})
logger = logging.getLogger(__name__)
logger.info("Login bem-sucedido para usuario_id=%s", usuario["id"])
```
```js
logger.info(`Processando pagamento do cartão final ${card.slice(-4)}`);  // sem chave, sem número completo
```

## PB-06 — Mover regra de negócio para controller / service / model

**Antes (rota faz tudo)**
```python
@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    task = Task.query.get(task_id)
    data = task.to_dict()
    if task.due_date:
        if task.due_date < datetime.utcnow():
            if task.status != 'done' and task.status != 'cancelled':
                data['overdue'] = True
    ...
```
**Depois**
```python
# models/task.py — regra do dado, em um lugar só
def is_overdue(self):
    return bool(self.due_date) and self.due_date < utcnow() and self.status not in ('done', 'cancelled')

# controllers/task_controller.py — fluxo
def get_task(task_id):
    task = task_model.get_or_404(task_id)
    return jsonify({**task.to_dict(), 'overdue': task.is_overdue()}), 200

# views/task_routes.py — só roteamento
task_bp.add_url_rule('/tasks/<int:task_id>', view_func=task_controller.get_task, methods=['GET'])
```
Ligar um serviço que estava sem uso (e-mail, notificação, pagamento) não pode criar chamada externa que o original não fazia: sem credencial configurada, o serviço só registra e retorna, sem abrir conexão.

Duplicações (AP-13) são resolvidas pelo mesmo movimento: a regra passa a existir uma vez e todos os pontos a chamam.

## PB-07 — Injeção de dependência e conexão por requisição

**Antes (Python)**
```python
db_connection = None
def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect(db_path, check_same_thread=False)
    return db_connection
```
**Depois (Python)**
```python
from flask import g, current_app

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DB_PATH"])
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_app(app):
    app.teardown_appcontext(close_db)
```
**Antes (Node)**
```js
let globalCache = {}; let totalRevenue = 0;
module.exports = { globalCache, totalRevenue };
```
**Depois (Node)**
```js
class CheckoutService {
  constructor({ userModel, courseModel, enrollmentModel, paymentGateway, cache }) { Object.assign(this, { userModel, courseModel, enrollmentModel, paymentGateway, cache }); }
}
// app.js cria as instâncias e injeta; nenhum módulo exporta estado mutável
```

## PB-08 — Error handler centralizado e middlewares configurados

**Antes**
```python
def listar_produtos():
    try:
        ...
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
```
```js
db.run(sql, [id], (err) => { res.send('ok'); });   // err ignorado
```
**Depois (Python)**
```python
# middlewares/error_handler.py
class AppError(Exception):
    def __init__(self, message, status=400, payload=None):
        super().__init__(message); self.message, self.status, self.payload = message, status, payload or {}

def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(err):
        return jsonify({"erro": err.message, **err.payload}), err.status

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        if isinstance(err, HTTPException):   # from werkzeug.exceptions import HTTPException
            return err                        # 404 de rota inexistente, 405 de método errado etc. seguem como o framework responde
        app.logger.exception("Erro inesperado")
        return jsonify({"erro": "Erro interno"}), 500
```
Atenção: no Flask, `@app.errorhandler(Exception)` também recebe as `HTTPException` do próprio framework. Sem o `isinstance` acima, rota inexistente e método não permitido passam a responder 500.
**Depois (Node)**
```js
// middlewares/errorHandler.js — registrado por último em app.js
module.exports = (logger) => (err, req, res, next) => {
  if (err.status) return res.status(err.status).send(err.message);
  logger.error(err);
  res.status(500).send('Erro interno');
};
const asyncHandler = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);
```
CORS: trocar `CORS(app)` por origens vindas da config (`CORS(app, origins=settings.CORS_ORIGINS)`), mantendo `*` só se for o comportamento exigido e estiver explícito na config. Mantenha o formato de mensagem de erro que o projeto já usava (`{"erro": ...}`, `{"error": ...}` ou texto).

## PB-09 — Eliminar N+1 com JOIN / eager loading / GROUP BY

**Antes**
```python
for row in pedidos:
    cursor2.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(row["id"]))
    for item in cursor2.fetchall():
        cursor3.execute("SELECT nome FROM produtos WHERE id = " + str(item["produto_id"]))
```
**Depois (SQL)**
```python
cursor.execute("""
    SELECT p.id AS pedido_id, i.produto_id, i.quantidade, i.preco_unitario, pr.nome AS produto_nome
    FROM pedidos p
    LEFT JOIN itens_pedido i ON i.pedido_id = p.id
    LEFT JOIN produtos pr ON pr.id = i.produto_id
    WHERE (? IS NULL OR p.usuario_id = ?)
    ORDER BY p.id
""", (usuario_id, usuario_id))
# agrupar as linhas por pedido em Python
```
**Depois (ORM)**
```python
tasks = Task.query.options(joinedload(Task.user), joinedload(Task.category)).all()
counts = dict(db.session.query(Task.status, func.count()).group_by(Task.status).all())
```

## PB-10 — Transação para escritas em várias etapas

**Antes (Python)**
```python
cursor.execute("INSERT INTO pedidos ...")
for item in itens:
    cursor.execute("INSERT INTO itens_pedido ...")
    cursor.execute("UPDATE produtos SET estoque = estoque - ...")
db.commit()
```
**Depois (Python)**
```python
with db:  # commit no fim, rollback automático em exceção
    cur = db.execute("INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)", (usuario_id, total))
    for item in itens:
        updated = db.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                             (item["quantidade"], item["produto_id"], item["quantidade"])).rowcount
        if updated == 0:
            raise AppError("Estoque insuficiente")
        db.execute("INSERT INTO itens_pedido (...) VALUES (?, ?, ?, ?)", (...))
```
**Depois (Node)**
```js
async function inTransaction(db, work) {
  await db.run('BEGIN');
  try { const result = await work(); await db.run('COMMIT'); return result; }
  catch (err) { await db.run('ROLLBACK'); throw err; }
}
```
Exclusão de registro pai: apagar ou tratar os filhos na mesma transação (ou `ON DELETE CASCADE`), mantendo a mensagem de resposta original se ela fizer parte do contrato.

## PB-11 — Substituir API deprecated

**Antes**
```python
from datetime import datetime
created_at = db.Column(db.DateTime, default=datetime.utcnow)
task = Task.query.get(task_id)
```
**Depois**
```python
from datetime import datetime, timezone

def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)   # mantém datetime "naive" em UTC, compatível com o banco existente

created_at = db.Column(db.DateTime, default=utcnow)
task = db.session.get(Task, task_id)
```
**Antes / Depois (Node / Express)**
```js
new Buffer(pwd)            →  Buffer.from(pwd)
url.parse(req.url)         →  new URL(req.url, `http://${req.headers.host}`)
res.send(404)              →  res.sendStatus(404)
res.json(201, body)        →  res.status(201).json(body)
```
Consulte a tabela de AP-16 no catálogo para o equivalente de cada API.

## PB-12 — Constantes nomeadas, validação única e limpeza

**Antes**
```python
if faturamento > 10000: desconto = faturamento * 0.1
elif faturamento > 5000: desconto = faturamento * 0.05
if len(title) < 3: ...
let u = req.body.usr; let cc = req.body.card;
import os, sys, json
```
**Depois**
```python
DESCONTO_POR_FAIXA = [(10000, 0.10), (5000, 0.05), (1000, 0.02)]   # (faturamento mínimo, percentual)

def calcular_desconto(faturamento):
    return next((faturamento * pct for minimo, pct in DESCONTO_POR_FAIXA if faturamento > minimo), 0)

MIN_TITLE_LENGTH, MAX_TITLE_LENGTH = 3, 200
def validate_task_payload(data, partial=False): ...   # um validador usado por criar e atualizar; checa presença, tipo e faixa
```
```js
const { usr: userName, eml: email, pwd: password, c_id: courseId, card: cardNumber } = req.body;  // nomes do contrato mantidos no corpo
```
Remover imports, variáveis, constantes e funções sem uso; substituir `if x: return True else: return False` por `return x`; validar o corpo (`None`, tipo, faixa, formato) antes de usar e responder 400 em vez de 500.

## PB-13 — Callbacks → async/await

**Antes**
```js
this.db.all("SELECT * FROM courses", [], (err, courses) => {
  let pending = courses.length;
  courses.forEach(c => {
    this.db.all("SELECT * FROM enrollments WHERE course_id = ?", [c.id], (err, enrollments) => {
      enrollments.forEach(enr => { this.db.get(..., (err, user) => { this.db.get(..., (err, payment) => {
        if (--pending === 0) res.json(report);
      }); }); });
    });
  });
});
```
**Depois**
```js
// database.js — wrapper de Promise sobre o sqlite3
const run = (sql, params = []) => new Promise((resolve, reject) =>
  db.run(sql, params, function (err) { err ? reject(err) : resolve({ lastID: this.lastID, changes: this.changes }); }));
const all = (sql, params = []) => new Promise((resolve, reject) =>
  db.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows))));

// models/reportModel.js — uma query com JOIN, ordem determinística
const rows = await all(`
  SELECT c.id AS course_id, c.title, u.name AS student, p.amount, p.status
  FROM courses c
  LEFT JOIN enrollments e ON e.course_id = c.id
  LEFT JOIN users u ON u.id = e.user_id
  LEFT JOIN payments p ON p.enrollment_id = e.id
  ORDER BY c.id, e.id`);
```

## PB-14 — Remover execução livre e exigir autenticação de admin

Três correções, sem exceção:

1. **Execução livre** (SQL, comando ou `eval` recebido do cliente): apague rota, controller e função de model. Não há versão "segura" de SQL livre.
2. **Ação administrativa** (reset, exclusão de usuário, relatório financeiro, gestão de papéis): proteja com autenticação **e** papel de admin, num middleware único. O papel é lido do banco a partir do id do token, nunca de dado enviado pelo cliente.
3. **Alteração de conta** (`PUT`/`PATCH` de usuário: senha, e-mail, papel, ativo): exija o próprio usuário ou um admin. Papel e ativo só mudam por admin; para os demais o valor atual é mantido, nunca rebaixado nem sobrescrito. Teste: anônimo trocando a senha do admin → 401; usuário comum → 403.

Use só o que a stack já traz (`itsdangerous` vem com o Flask; `crypto` vem com o Node). O segredo de assinatura vem da config (`SECRET_KEY`; aleatório se ausente). Credenciais de teste e o contrato resultante: `mvc-guidelines.md`, seção 4.

**Cobertura:** percorra o mapa de endpoints e marque cada rota como pública, própria (dono ou admin) ou admin, conforme a tabela de níveis de `mvc-guidelines.md`, seção 4. Toda rota `DELETE` é de admin. Toda rota citada no `File`/`Description` do AP-06 tem marca e evidência. A tabela vai na saída da Fase 3.

**Antes (Python)**
```python
@app.route("/admin/query", methods=["POST"])
def executar_query():
    cursor.execute(request.get_json().get("sql", ""))        # qualquer SQL, anônimo

@app.route("/admin/reset-db", methods=["POST"])
def reset_database():
    ...                                                      # apaga tudo, anônimo

return {"token": "fake-jwt-token-" + str(user.id)}
```
**Depois (Python)** — `/admin/query` deixa de existir
```python
# services/token_service.py
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="auth")

def emitir_token(usuario_id):
    return _serializer().dumps({"sub": usuario_id})

def ler_token(token):
    try:
        return _serializer().loads(token, max_age=current_app.config["TOKEN_MAX_AGE"])["sub"]
    except (BadSignature, SignatureExpired):
        return None

# middlewares/auth.py
def require_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        scheme, _, token = request.headers.get("Authorization", "").partition(" ")
        usuario_id = ler_token(token) if scheme == "Bearer" and token else None
        usuario = usuario_model.buscar_por_id(usuario_id) if usuario_id else None
        if usuario is None:
            raise AppError("Autenticação obrigatória", 401)
        if usuario["tipo"] != "admin":
            raise AppError("Acesso restrito a administradores", 403)
        return view(*args, **kwargs)
    return wrapper

# views/admin_routes.py
admin_bp.add_url_rule("/admin/reset-db", view_func=require_admin(admin_controller.reset_database), methods=["POST"])
```
**Antes (Node)**
```js
app.get('/api/admin/financial-report', report);   // anônimo
app.delete('/api/users/:id', remove);             // anônimo
```
**Depois (Node)**
```js
// services/tokenService.js
const sign = (data) => crypto.createHmac('sha256', config.secretKey).update(data).digest('base64url');
const issue = (userId) => {
  const body = Buffer.from(JSON.stringify({ sub: userId, exp: Date.now() + config.tokenTtlMs })).toString('base64url');
  return `${body}.${sign(body)}`;
};
const read = (token = '') => {
  const [body, signature] = token.split('.');
  if (!body || !signature) return null;
  const expected = Buffer.from(sign(body)), received = Buffer.from(signature);
  if (expected.length !== received.length || !crypto.timingSafeEqual(expected, received)) return null;
  const { sub, exp } = JSON.parse(Buffer.from(body, 'base64url').toString());
  return exp > Date.now() ? sub : null;
};

// middlewares/requireAdmin.js
module.exports = ({ tokenService, userModel }) => asyncHandler(async (req, res, next) => {
  const [scheme, token] = (req.headers.authorization || '').split(' ');
  const id = scheme === 'Bearer' ? tokenService.read(token) : null;
  const user = id ? await userModel.findById(id) : null;
  if (!user) throw new AppError('Autenticação obrigatória', 401);
  if (user.role !== 'admin') throw new AppError('Acesso restrito a administradores', 403);
  next();
});

// views/adminRoutes.js
router.get('/api/admin/financial-report', requireAdmin, asyncHandler(report));
router.delete('/api/users/:id', requireAdmin, asyncHandler(remove));
```
**Depois de aplicar, prove:** sem token → 401; token inventado → 401; usuário comum → 403; admin → a mesma resposta de antes; rota de execução livre → 404.
