# Catálogo de Anti-patterns (Fase 2)

Cada entrada tem: **ID**, **severidade**, **sinais de detecção** (o que procurar no código, independente da linguagem) e **exemplos** por stack. A correção de cada um está no `refactoring-playbook.md` (coluna "Playbook").

## Escala de severidade

| Severidade | Critério |
|---|---|
| **CRITICAL** | Falha grave de segurança ou de arquitetura: expõe dados sensíveis, permite injeção, ou viola completamente a separação de responsabilidades (God Class com banco + regras + rotas). |
| **HIGH** | Forte violação de MVC/SOLID que dificulta manutenção e testes: regra de negócio no controller/rota, acoplamento sem injeção de dependência, estado global mutável, configuração insegura de runtime, escrita em várias etapas sem transação. |
| **MEDIUM** | Padronização, duplicação ou performance moderada: N+1, middleware inadequado, validação ausente, erro não centralizado, API deprecated. |
| **LOW** | Legibilidade: nomes ruins, magic numbers, imports mortos, log por `print`. |

Regra de desempate: se o mesmo trecho cabe em dois anti-patterns, registre ambos só se as correções forem diferentes; senão, fique com o de maior severidade.

## Índice

| ID | Anti-pattern | Severidade | Playbook |
|---|---|---|---|
| AP-01 | Credenciais / segredos hardcoded | CRITICAL | PB-01 |
| AP-02 | SQL Injection | CRITICAL | PB-02 |
| AP-03 | God Class / God File | CRITICAL | PB-03 |
| AP-04 | Armazenamento inseguro de senha | CRITICAL | PB-04 |
| AP-05 | Exposição de dados sensíveis (resposta ou log) | CRITICAL | PB-05 |
| AP-06 | Endpoint perigoso sem autenticação | CRITICAL | PB-14 |
| AP-07 | Regra de negócio no controller/rota (Fat Controller) | HIGH | PB-06 |
| AP-08 | Estado global mutável / conexão global compartilhada | HIGH | PB-07 |
| AP-09 | Acoplamento sem injeção de dependência | HIGH | PB-07 |
| AP-10 | Configuração insegura de runtime (debug em produção) | HIGH | PB-01 |
| AP-11 | Escrita em várias etapas sem transação / dados órfãos | HIGH | PB-10 |
| AP-12 | Queries N+1 | MEDIUM | PB-09 |
| AP-13 | Lógica duplicada | MEDIUM | PB-06 |
| AP-14 | Validação de entrada ausente | MEDIUM | PB-12 |
| AP-15 | Tratamento de erro não centralizado / erro engolido | MEDIUM | PB-08 |
| AP-16 | Uso de API deprecated | MEDIUM | PB-11 |
| AP-17 | Callback hell / agregação assíncrona manual | MEDIUM | PB-13 |
| AP-18 | Middleware inadequado (CORS aberto, sem parser, ordem errada) | MEDIUM | PB-08 |
| AP-19 | Magic numbers / literais soltos | LOW | PB-12 |
| AP-20 | Nomes ruins | LOW | PB-12 |
| AP-21 | `print`/`console.log` como log | LOW | PB-05 |
| AP-22 | Código morto: imports, variáveis e funções não usados | LOW | PB-12 |

---

## CRITICAL

### AP-01 — Credenciais / segredos hardcoded
**Sinais:** atribuição de literal a nomes como `SECRET_KEY`, `password`, `pass`, `pwd`, `token`, `api_key`, `apiKey`, `secret`, `dbPass`, `smtp*`, `*_KEY`; prefixos de chave real (`pk_live_`, `sk_live_`, `AKIA`, `ghp_`); strings de conexão com usuário:senha; objeto `config` com segredos literais.
- Python: `app.config["SECRET_KEY"] = "minha-chave"`; `self.email_password = 'senha123'`
- Node: `const config = { dbPass: "...", paymentGatewayKey: "pk_live_..." }`

### AP-02 — SQL Injection
**Sinais:** SQL montado com dado externo por concatenação (`+`), interpolação (f-string, `%`, `.format`, template string `${}`) e passado ao `execute`/`run`/`query`. Inclui cláusulas dinâmicas (`LIKE '%" + termo + "%'`) e `WHERE id = " + str(id)` (mesmo com `int` na rota, o padrão é inseguro e se repete com strings). Endpoint que executa SQL recebido no corpo também é AP-06.
- Python: `cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "'")`
- Node: ``db.all(`SELECT * FROM users WHERE name = '${name}'`)``
**Não é** AP-02: placeholders (`?`, `%s`, `:nome`, `$1`) com parâmetros separados, ou ORM com filtros.

### AP-03 — God Class / God File
**Sinais:** um arquivo ou classe que reúne **três ou mais** destas responsabilidades: conexão/schema do banco, seed, definição de rotas, regra de negócio, formatação de resposta, integração externa (pagamento, e-mail). Também: um único módulo de "models" com funções de vários domínios (produtos, usuários, pedidos, relatórios) acima de ~250 linhas. Nomes como `AppManager`, `Manager`, `Utils` gigantes, `helpers` com regra de domínio.
- Reporte o intervalo de linhas da classe/arquivo inteiro e liste as responsabilidades com suas linhas.
- **Resíduo em projeto já refatorado** (registre como **MEDIUM**, não CRITICAL): um módulo de banco que ainda junta conexão, criação de schema e seed, ou seed escrito no entry point. Os três devem ser módulos distintos (PB-03).

### AP-04 — Armazenamento inseguro de senha
**Sinais:** senha gravada ou comparada em texto puro (`WHERE senha = ?`, `pass = req.body.pwd`); hash rápido/sem salt (`md5`, `sha1`, `sha256` simples); "hash" caseiro (base64, loops, substring); senha padrão quando ausente (`p || "123456"`); seeds com senhas em claro.

### AP-05 — Exposição de dados sensíveis
**Sinais:** campo `senha`/`password`/hash em `to_dict()`/serialização devolvida pela API; segredo de configuração devolvido em endpoint (ex.: `/health` com `secret_key`); log com cartão, senha, token ou chave (`console.log(\`cartão ${cc}\`)`); stack trace ou `str(e)` do banco na resposta ao cliente (registre também AP-15).

### AP-06 — Endpoint perigoso sem autenticação
**Sinais:** rota que executa SQL/comando recebido do cliente (`/admin/query`, `eval`, `exec`), apaga ou reseta dados em massa (`/admin/reset-db`), exclui usuários, ou expõe relatórios financeiros/administrativos — sem verificação de identidade ou papel. Também: o middleware de autenticação não confere o campo de ativo quando o usuário tem um, e o token emitido antes da desativação continua valendo. Também: login que devolve token falso (`'fake-jwt-token-' + id`) e campo de papel (`role`, `tipo`, `is_admin`) aceito do corpo da requisição na criação/edição de usuário (escalada de privilégio).

---

## HIGH

### AP-07 — Regra de negócio no controller/rota (Fat Controller)
**Sinais:** handler HTTP que, além de ler a requisição e devolver a resposta, faz: validações de domínio (faixas de preço, estados válidos), cálculos (descontos, totais, estatísticas, atraso), decisões de negócio (aprovar pagamento por prefixo de cartão), montagem manual de entidades campo a campo, disparo de notificações. Handler com mais de ~30 linhas é forte indício. Em projeto com pasta `services/`, serviço que existe e não é chamado pela rota também conta. Vale também para o **controller**: acesso a ORM, sessão ou conexão (`Model.query`, `db.session`, SQL), cálculos, estatísticas e agregações feitos nele; e serviço chamado em só um dos fluxos que o exigem (ex.: notificação na criação, mas não quando a atualização reatribui o registro).

### AP-08 — Estado global mutável / conexão global compartilhada
**Sinais:** variável de módulo alterada em runtime (`global db_connection`, `let globalCache = {}`, `let totalRevenue = 0` exportados); conexão única criada sob demanda e reutilizada por todas as requisições (`check_same_thread=False`); cache em objeto global sem dono.

### AP-09 — Acoplamento sem injeção de dependência
**Sinais:** controllers/models chamando diretamente `get_db()` global, `new Database()` dentro da classe de domínio, `smtplib.SMTP(...)` dentro do método de negócio; impossível substituir a dependência em teste. Normalmente aparece junto com AP-08 — registre os dois só se as linhas forem diferentes.

### AP-10 — Configuração insegura de runtime
**Sinais:** `debug=True` / `DEBUG = True` fixo, servidor em `0.0.0.0` com debugger (Werkzeug permite executar código pela página de erro), `NODE_ENV` ignorado, porta e ambiente fixos no código em vez de vir da configuração.

### AP-11 — Escrita em várias etapas sem transação / dados órfãos
**Sinais:** sequência de `INSERT`/`UPDATE`/`DELETE` dependentes (pedido + itens + estoque; matrícula + pagamento + auditoria) sem `BEGIN/COMMIT/ROLLBACK` ou `session` única; verificação e baixa de estoque em comandos separados; exclusão de registro pai sem tratar filhos (ex.: apagar usuário e deixar matrículas/pagamentos). **Transação existente também conta** quando: `BEGIN` é aberto numa conexão única compartilhada sem serialização (requisições simultâneas falham com "cannot start a transaction within a transaction"); escritas avulsas na mesma conexão podem cair dentro da transação de outra requisição; ou uma escrita do caso de uso fica fora dela (ex.: usuário criado antes do `BEGIN`, que sobra quando o pagamento é recusado).

---

## MEDIUM

### AP-12 — Queries N+1
**Sinais:** query dentro de laço sobre o resultado de outra query (`for pedido in pedidos: SELECT ... WHERE pedido_id = ...`); `Model.query.get(x.fk)` dentro de `for`; acesso a relação lazy (`len(u.tasks)`) em laço; `forEach` com `db.get` aninhado; contagens repetidas (`filter_by(status=...).count()` uma por status) que poderiam ser um `GROUP BY`.

### AP-13 — Lógica duplicada
**Sinais:** blocos iguais ou quase iguais em dois ou mais lugares (mapeamento linha→dicionário, validação de criar × atualizar, regra "está atrasada" reescrita em várias rotas); função utilitária ou método de modelo que já resolve e não é usado; listas de valores válidos repetidas.

### AP-14 — Validação de entrada ausente
**Sinais:** campos do corpo usados sem checar presença, tipo e faixa (`dados.get(...)` com `dados` possivelmente `None`; comparação numérica com valor que pode ser string; `int(request.args[...])` sem tratamento); validação feita na criação e esquecida na atualização; formato (e-mail, cor, data) não verificado apesar de existir helper. Procure campo a campo, em criar, atualizar, login e checkout: presença checada sem checar **tipo** (número, objeto, lista ou `null` onde se espera texto, inclusive e-mail e cartão), corpo que não é objeto, lista que não é lista, booleano inválido, JSON malformado — tudo o que hoje dá 500 ou é aceito.

### AP-15 — Tratamento de erro não centralizado / erro engolido
**Sinais:** `try/except` repetido em cada handler; `except:` ou `except Exception` sem tipo; `catch` vazio; callback que ignora `err`; resposta com `str(e)`; ausência de handler global (`@app.errorhandler`, middleware de erro do Express `(err, req, res, next)`).

### AP-16 — Uso de API deprecated
**Sinais:** chamada a API marcada como deprecated/legada/removida pela linguagem ou biblioteca na versão do manifesto. Sempre recomendar o equivalente moderno. Confirme a versão no manifesto antes de reportar. Liste só as linhas que contêm a chamada exata da tabela (busque o texto, ex.: `.query.get(`, `utcnow(`); não inclua consultas vizinhas do mesmo model.

| Stack | Deprecated | Equivalente moderno |
|---|---|---|
| Python ≥ 3.12 | `datetime.utcnow()`, `datetime.utcfromtimestamp()` | `datetime.now(timezone.utc)`, `datetime.fromtimestamp(ts, timezone.utc)` |
| Python ≥ 3.12 | adaptadores padrão de `datetime` do `sqlite3` | adaptador/conversor explícito ou armazenar ISO 8601 |
| Python | `pkg_resources` | `importlib.metadata` / `importlib.resources` |
| Python ≥ 3.12 | `distutils` (removido) | `setuptools` / `packaging` |
| SQLAlchemy ≥ 2.0 | `Model.query.get(id)` / `Query.get()` (LegacyAPIWarning) | `db.session.get(Model, id)` |
| SQLAlchemy ≥ 2.0 | `Model.query.filter(...)` estilo 1.x | `db.session.execute(db.select(Model).where(...))` (preferível em código novo) |
| Flask ≥ 2.3 | `@app.before_first_request` (removido) | inicialização no app factory / `with app.app_context()` |
| Flask ≥ 2.3 | `app.json_encoder`, `flask.json.JSONEncoder`, `JSON_AS_ASCII`, `JSON_SORT_KEYS` | `app.json` (provider) |
| Flask ≥ 3.0 | `flask.escape`, `flask.Markup` | `markupsafe.escape`, `markupsafe.Markup` |
| Node.js | `new Buffer(x)` | `Buffer.from(x)` / `Buffer.alloc(n)` |
| Node.js | `url.parse()` | `new URL()` |
| Node.js | `fs.exists()` | `fs.existsSync()` / `fs.promises.access()` |
| Node.js ≥ 22 | `crypto.createCipher()` (removido) | `crypto.createCipheriv()` |
| Node.js | `util.isArray()` e demais `util.is*` | `Array.isArray()` / `typeof` |
| Express 4 | `req.param(nome)` | `req.params` / `req.query` / `req.body` |
| Express 4 | `res.send(status)`, `res.json(status, body)`, `res.sendfile()`, `app.del()` | `res.status(s).send()`, `res.status(s).json(body)`, `res.sendFile()`, `app.delete()` |
| Express ≥ 4.16 | `bodyParser()` sem método / dependência só para JSON | `express.json()` / `express.urlencoded()` |

Se nenhum uso de API deprecated for encontrado, diga isso explicitamente no relatório (seção "Deprecated APIs").

### AP-17 — Callback hell / agregação assíncrona manual
**Sinais:** três ou mais níveis de callbacks aninhados; contadores manuais (`pending--; if (pending === 0) res.json(...)`) para saber quando terminou; resultado cuja ordem varia entre execuções; `res` enviado de dentro de vários níveis.

### AP-18 — Middleware inadequado
**Sinais:** `CORS(app)` / `cors()` liberando qualquer origem sem configuração, ou `*` como valor **padrão** da configuração de origens; ausência de parser de corpo ou de handler de erro; autenticação feita dentro de cada rota em vez de middleware; middleware registrado depois das rotas que deveria proteger.

---

## LOW

### AP-19 — Magic numbers / literais soltos
**Sinais:** números e strings com significado de negócio no meio do código (`if faturamento > 10000: desconto = faturamento * 0.1`, `len(nome) > 200`, `priority <= 2`, `'#000000'`, `port: 3000`); listas de valores válidos inline; constantes definidas e não usadas enquanto os literais se repetem.

### AP-20 — Nomes ruins
**Sinais:** variáveis de uma letra ou abreviações crípticas fora de laços curtos (`u`, `e`, `p`, `cc`, `cid`); nomes que mentem ou depreciam (`badCrypto`, `AppManager` para algo que faz tudo); parâmetro `id` que sombreia built-in; mistura de idiomas no mesmo módulo sem critério.

### AP-21 — `print`/`console.log` como log
**Sinais:** `print(...)`/`console.log(...)` para registrar eventos ou erros, sem nível nem formato; mensagens que simulam integração ("ENVIANDO EMAIL"). Se o log contém dado sensível, é AP-05 (CRITICAL).

### AP-22 — Código morto
**Sinais:** imports não usados (`import os, sys, json` sem uso); variáveis e exports nunca lidos; funções, constantes e métodos definidos e não chamados; `if x: return True else: return False` (verbosidade equivalente a retornar a expressão).
