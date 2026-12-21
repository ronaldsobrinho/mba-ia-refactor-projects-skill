================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0 (flask-sqlalchemy 3.1.1 / SQLAlchemy 2.1.10, Python 3.14.6)
Files:   15 analyzed | ~1158 lines of code

## Summary
CRITICAL: 4 | HIGH: 3 | MEDIUM: 5 | LOW: 2

## Findings

### [CRITICAL] Credenciais / segredos hardcoded (AP-01)
File: app.py:13, services/notification_service.py:7-10
Description: `app.config['SECRET_KEY'] = 'super-secret-key-123'` fica fixo no código-fonte; `NotificationService` guarda host, usuário e senha SMTP reais (`self.email_password = 'senha123'`) como atributos literais da classe.
Impact: Qualquer pessoa com acesso ao repositório tem a chave de sessão/assinatura da aplicação e as credenciais de e-mail; a rotação de segredo exige novo deploy de código, e um vazamento do repo compromete sessões e a conta de e-mail.
Recommendation: Mover todos os segredos para variáveis de ambiente lidas na inicialização (PB-01), com `.env.example` documentando os nomes.

### [CRITICAL] Armazenamento inseguro de senha (AP-04)
File: models/user.py:27-32
Description: `set_password` grava a senha com `hashlib.md5(pwd.encode()).hexdigest()` — hash rápido, sem salt, e `check_password` repete o mesmo cálculo para comparar.
Impact: MD5 é quebrado por rainbow tables/força bruta em segundos; qualquer vazamento do banco (`instance/tasks.db`) expõe as senhas reais de todos os usuários, incluindo as do seed (`1234`, `abcd`, `pass`).
Recommendation: Trocar por hash de senha forte com salt (ex.: `werkzeug.security.generate_password_hash`/`check_password_hash` ou `bcrypt`) (PB-04).

### [CRITICAL] Exposição de dados sensíveis (AP-05)
File: models/user.py:21; routes/user_routes.py:33, 85-86, 129, 209
Description: `User.to_dict()` inclui `'password': self.password` (o hash), e esse dicionário é devolvido diretamente por `get_user`, `create_user`, `update_user` e `login`.
Impact: Todo hash de senha de qualquer usuário fica acessível por requisições simples (`GET /users/<id>`, `POST /login`), reduzindo o ataque a apenas quebrar o MD5 exposto — nem precisa de acesso ao banco.
Recommendation: Remover o campo de senha da serialização pública e usar um serializador de saída dedicado que nunca inclua segredos (PB-05).

### [CRITICAL] Endpoint perigoso sem autenticação (AP-06)
File: routes/user_routes.py:52, 71-72, 119-122, 210; routes/task_routes.py:225-238; routes/report_routes.py:211-223
Description: Não existe nenhuma verificação de identidade/sessão em nenhuma rota do projeto. `login` devolve um token fixo e previsível (`'fake-jwt-token-' + str(user.id)`, linha 210) que não é validado em lugar nenhum; `create_user`/`update_user` aceitam `role` vindo do corpo da requisição (linhas 52, 71-72, 119-122), permitindo qualquer chamador se tornar `admin`; e as rotas destrutivas (`DELETE /tasks/<id>`, `DELETE /users/<id>`, `DELETE /categories/<id>`) excluem dados sem checar quem está chamando.
Impact: Qualquer cliente anônimo pode virar admin, apagar qualquer task/usuário/categoria e ler relatórios administrativos — não há barreira alguma de autorização na API.
Recommendation: Implementar autenticação real (token assinado/JWT verdadeiro) e um middleware/decorator de autorização por papel antes de qualquer rota sensível ou destrutiva (PB-14); nunca aceitar `role` do corpo em criação/edição feita pelo próprio usuário.

### [HIGH] Regra de negócio no controller/rota (Fat Controller) (AP-07)
File: routes/task_routes.py:11-63, 85-154, 273-299; routes/report_routes.py:12-101, 103-155
Description: Rotas como `get_tasks`, `create_task`, `update_task`, `task_stats`, `summary_report` e `user_report` fazem validação de domínio, cálculo de atraso, contagens e agregações estatísticas inteiras dentro do handler HTTP (handlers de 50 a 90 linhas). `services/notification_service.py` existe mas não é chamado por nenhuma rota — a camada de serviço é só nominal.
Impact: Regra de negócio espalhada nas rotas não pode ser testada sem subir o Flask, é reimplementada com pequenas divergências em cada lugar, e cresce sem limite a cada novo requisito.
Recommendation: Extrair a lógica para controllers/services dedicados por domínio e manter a rota só com parse de entrada + chamada + resposta (PB-06).

### [HIGH] Configuração insegura de runtime (AP-10)
File: app.py:9-13, 34
Description: `app.run(debug=True, host='0.0.0.0', port=5000)` fixa debug, host e porta no código; a `SQLALCHEMY_DATABASE_URI` e o `SECRET_KEY` também são valores fixos, sem diferenciação entre ambiente de desenvolvimento e produção.
Impact: Com `debug=True` exposto em `0.0.0.0`, o debugger interativo do Werkzeug permite execução remota de código arbitrário caso a aplicação suba assim fora do ambiente local.
Recommendation: Externalizar porta, host, debug e URI do banco para configuração por ambiente, desligando debug por padrão (PB-01).

### [HIGH] Escrita sem tratar órfãos (AP-11)
File: routes/report_routes.py:211-223; models/task.py:14
Description: `delete_category` apaga a `Category` sem atualizar ou impedir a exclusão quando existem `Task`s com aquele `category_id` (FK `nullable=True`, sem `ondelete`/cascade configurado).
Impact: Tasks ficam com `category_id` apontando para um registro que não existe mais; `get_categories`/relatórios que fazem `Category.query.get(t.category_id)` passam a retornar `None` silenciosamente para essas tasks.
Recommendation: Ao excluir a categoria, decidir e aplicar explicitamente a política (bloquear se houver tasks vinculadas, ou colocar `category_id = None` nelas) dentro da mesma transação (PB-10).

### [MEDIUM] Queries N+1 (AP-12)
File: routes/task_routes.py:41-57; routes/user_routes.py:14-24; routes/report_routes.py:53-68, 157-165
Description: `get_tasks` faz `User.query.get`/`Category.query.get` dentro do loop de tasks; `get_users` acessa `len(u.tasks)` (lazy load) por usuário no loop; `summary_report` roda `Task.query.filter_by(user_id=u.id).all()` por usuário e `get_categories` roda `Task.query.filter_by(category_id=c.id).count()` por categoria.
Impact: O número de queries cresce linearmente com o número de tasks/usuários/categorias, degradando a resposta à medida que o banco cresce.
Recommendation: Resolver os relacionamentos com `join`/`joinedload` ou uma única query agregada (`GROUP BY`) em vez de consultar dentro do laço (PB-09).

### [MEDIUM] Lógica duplicada (AP-13)
File: models/task.py:38-60; routes/task_routes.py:17-39, 71-80, 110, 177, 284-287; routes/user_routes.py:61, 106, 162-180; routes/report_routes.py:34-37, 132-135; utils/helpers.py:19-23, 74-79
Description: O cálculo "task atrasada" (due_date no passado e status não finalizado) é reescrito igual em 6 lugares diferentes, apesar de já existir `Task.is_overdue()` (nunca chamado); a lista de status válidos é repetida em várias rotas e no `Task.validate_status` (nunca chamado); a serialização manual de task é reescrita em `get_tasks`/`get_user_tasks` apesar de `Task.to_dict()` já existir; a validação de e-mail por regex é repetida em `create_user`/`update_user` apesar de `utils/helpers.validate_email` já existir (também não usado).
Impact: Uma correção na regra de "atrasada" ou na lista de status precisa ser replicada manualmente em todos os pontos, com alto risco de ficarem divergentes (já há 6 cópias para sincronizar).
Recommendation: Centralizar cada regra em um único lugar (model ou service) e fazer todas as rotas chamarem essa implementação (PB-06).

### [MEDIUM] Validação de entrada ausente (AP-14)
File: routes/report_routes.py:196-203; routes/task_routes.py:260-264
Description: `update_category` chama `'name' in data` (linha 197) sem checar antes se `data` (vindo de `request.get_json()`, linha 196) é `None`; `search_tasks` faz `int(priority)` (linha 261) e `int(user_id)` (linha 264) direto nos parâmetros de query, sem tratar valor não numérico.
Impact: Um `PUT /categories/<id>` sem corpo JSON gera `TypeError` não tratado (500 HTML em vez de JSON); `GET /tasks/search?priority=abc` gera `ValueError` não tratado — ambos quebram o contrato de erro da API.
Recommendation: Validar presença, tipo e faixa de cada campo antes de usá-lo, devolvendo 400 com mensagem clara (PB-12).

### [MEDIUM] Tratamento de erro não centralizado (AP-15)
File: app.py (ausência de errorhandler); routes/task_routes.py:62, 151-154, 221-223, 236-238; routes/user_routes.py:87-90, 130-132, 149-151; routes/report_routes.py:186-188, 207-209, 221-223
Description: Cada rota de escrita repete seu próprio `try/except Exception`/`except:` genérico (inclusive `except:` sem tipo em `get_tasks` linha 62 e nos deletes); não existe `@app.errorhandler` global em `app.py` para 404, 405 ou 500.
Impact: Erros inesperados fora desses blocos (como os dois casos do AP-14) caem no handler padrão do Flask e voltam como HTML, quebrando o formato JSON esperado pelo cliente da API; a duplicação do `try/except` dificulta mudar o formato de erro em um só lugar.
Recommendation: Registrar handlers centrais de erro (`@app.errorhandler`) e remover os try/except repetidos das rotas onde possível (PB-08).

### [MEDIUM] Middleware inadequado (AP-18)
File: app.py:15
Description: `CORS(app)` é chamado sem nenhuma restrição de origem, método ou cabeçalho.
Impact: Qualquer site de terceiros pode fazer requisições autenticadas (quando houver autenticação) à API a partir do navegador do usuário.
Recommendation: Restringir `CORS` às origens, métodos e headers realmente necessários via configuração (PB-08).

### [LOW] `print` como log (AP-21)
File: routes/task_routes.py:149, 153, 219, 234; routes/user_routes.py:83, 89, 147; services/notification_service.py:21, 24
Description: Eventos de negócio e erros são registrados com `print(...)` (ex.: `print(f"Task criada: ...")`, `print(f"Erro ao criar task: {str(e)}")`), sem nível, formato ou destino configurável.
Impact: Não há como filtrar por severidade, redirecionar ou desligar esses logs em produção; erros reais se perdem junto com logs informativos no mesmo stream.
Recommendation: Trocar por um logger configurado (`logging`) com níveis apropriados (PB-05).

### [LOW] Código morto (AP-22)
File: services/notification_service.py:1-49; utils/helpers.py:19-116; models/task.py:38-60; models/user.py:34-38; app.py:7; routes/task_routes.py:7; routes/user_routes.py:6; routes/report_routes.py:8
Description: `NotificationService` inteiro nunca é instanciado; em `utils/helpers.py`, `validate_email`, `sanitize_string`, `generate_id`, `log_action`, `is_valid_color`, `process_task_data` e as 6 constantes (`VALID_STATUSES` etc.) nunca são chamados/lidos, e `format_date`/`calculate_percentage` são importados em `report_routes.py:7` mas nunca invocados; `Task.validate_status`, `Task.validate_priority`, `Task.is_overdue` e `User.is_admin` nunca são chamados; `app.py:7`, `task_routes.py:7`, `user_routes.py:6` e `report_routes.py:8` importam `os`/`sys`/`json`/`time`/`hashlib` sem uso.
Impact: Quase 200 linhas de código morto (serviço + utils) sugerem uma camada de validação/serviço que foi planejada e abandonada, confundindo quem lê o projeto sobre qual implementação é a "oficial".
Recommendation: Remover o que não é usado ou — quando a intenção for reaproveitar — ligar de fato as rotas a essas implementações (PB-12).

## Deprecated APIs
- models/category.py:11; models/task.py:15, 16, 52; models/user.py:14; services/notification_service.py:35; utils/helpers.py:38; routes/task_routes.py:31, 72, 215, 285; routes/user_routes.py:172; routes/report_routes.py:35, 42, 45, 71, 133; seed.py:66, 67, 69, 70, 74 — `datetime.utcnow()` (deprecated no Python ≥ 3.12; projeto roda em Python 3.14.6) → `datetime.now(timezone.utc)`
- routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227; routes/user_routes.py:29, 94, 136, 155; routes/report_routes.py:105, 192, 213 — `Model.query.get(id)` (API legada do SQLAlchemy 1.x; projeto usa SQLAlchemy 2.1.10 via flask-sqlalchemy 3.1.1) → `db.session.get(Model, id)`

================================
Total: 14 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
