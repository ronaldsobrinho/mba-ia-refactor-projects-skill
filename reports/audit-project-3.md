================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0
Files:   15 analyzed | ~1168 lines of code

## Summary
CRITICAL: 4 | HIGH: 3 | MEDIUM: 6 | LOW: 4

## Findings

### [CRITICAL] Credenciais / segredos hardcoded (AP-01)
File: app.py:13, services/notification_service.py:7-10
Description: `app.config['SECRET_KEY'] = 'super-secret-key-123'` está fixo no código-fonte; `NotificationService.__init__` grava `email_host`, `email_user` e `email_password = 'senha123'` como literais na classe.
Impact: Qualquer pessoa com acesso ao repositório (ou a um dump do bytecode) obtém a chave de sessão/assinatura da aplicação e a credencial de uma conta de e-mail real, podendo forjar sessões ou enviar e-mail em nome do domínio.
Recommendation: Mover SECRET_KEY e as credenciais de e-mail para variáveis de ambiente lidas via config por ambiente (PB-01), removendo todo literal sensível do código.

### [CRITICAL] Armazenamento inseguro de senha (AP-04)
File: models/user.py:27-32
Description: `set_password` grava `hashlib.md5(pwd.encode()).hexdigest()` e `check_password` compara o mesmo hash — MD5 sem salt, algoritmo quebrado e rápido para força bruta/rainbow table.
Impact: Um vazamento do banco (`tasks.db`) permite recuperar todas as senhas originais dos usuários em minutos com ferramentas comuns de crack de hash.
Recommendation: Trocar MD5 por um hash de senha lento e salgado (PB-04), ex. `werkzeug.security.generate_password_hash`/`check_password_hash`, e nunca aceitar senha padrão.

### [CRITICAL] Exposição de dados sensíveis (AP-05)
File: models/user.py:16-25 (campo `password` na linha 21), usado em routes/user_routes.py:33, 86, 129, 209
Description: `User.to_dict()` inclui o hash da senha; `get_user`, `create_user`, `update_user` e `login` devolvem esse dicionário diretamente na resposta JSON.
Impact: Qualquer cliente que chame `GET /users/<id>`, `POST /users`, `PUT /users/<id>` ou `POST /login` recebe o hash da senha do usuário, facilitando ataque offline mesmo sem acesso ao banco.
Recommendation: Remover o campo de senha da serialização pública (PB-05) — `to_dict()` nunca deve incluir `password`; criar uma representação separada só para uso interno, se necessário.

### [CRITICAL] Endpoint perigoso sem autenticação (AP-06)
File: routes/user_routes.py:52, 71-78, 119-122, 207-211; ausência de qualquer verificação de identidade/papel em todo routes/task_routes.py e routes/report_routes.py
Description: `login` devolve um token falso (`'fake-jwt-token-' + str(user.id)`, linha 210) que nenhuma rota valida; `create_user`/`update_user` aceitam `role` vindo direto do corpo da requisição (linhas 52, 78, 119-122), permitindo que qualquer chamador se cadastre ou se promova como `admin`; e não existe nenhum middleware/decorator de autenticação protegendo exclusões (`DELETE /users/<id>`, `DELETE /tasks/<id>`, `DELETE /categories/<id>`) nem relatórios administrativos (`/reports/summary`, `/reports/user/<id>`).
Impact: Qualquer pessoa sem login pode virar admin, apagar qualquer usuário/tarefa/categoria ou ler relatórios de produtividade de todos os usuários — não há barreira nenhuma de autorização na API.
Recommendation: Implementar autenticação real com verificação de token em middleware/decorator (PB-14), ignorar `role` enviado por quem não é admin autenticado, e proteger rotas destrutivas e administrativas com checagem de papel.

### [HIGH] Regra de negócio no controller/rota — Fat Controller (AP-07)
File: routes/task_routes.py:12-63, 273-299; routes/report_routes.py:13-101, 103-155; services/notification_service.py:1-49
Description: Handlers HTTP calculam atraso, estatísticas e produtividade diretamente nas rotas (loops e condicionais de negócio dentro de `get_tasks`, `task_stats`, `summary_report`, `user_report`); existe uma camada `services/` com `NotificationService`, mas nenhuma rota de criação/atribuição de task a chama.
Impact: Regra de negócio fica acoplada ao transporte HTTP, impossível de testar sem subir o Flask, e duplicada entre handlers (ver AP-13); o serviço de notificação nunca dispara, então usuários nunca são avisados de tasks atribuídas/atrasadas apesar do código existir.
Recommendation: Extrair os cálculos para funções/serviços de domínio chamados pelos controllers (PB-06), e invocar `NotificationService` (ou removê-lo, se a notificação não for requisito) a partir do fluxo de criação/atualização de task.

### [HIGH] Configuração insegura de runtime (AP-10)
File: app.py:11-13, 34
Description: `SQLALCHEMY_DATABASE_URI`, `SECRET_KEY` e a chamada final `app.run(debug=True, host='0.0.0.0', port=5000)` estão todos fixos no código, com `debug=True` exposto publicamente (`0.0.0.0`).
Impact: Em produção, o debugger interativo do Werkzeug fica acessível a qualquer pessoa na rede e permite execução arbitrária de código a partir da página de erro; a URI do banco não pode variar por ambiente sem editar código.
Recommendation: Mover URI, secret key, debug e porta para configuração por ambiente (PB-01), com `debug` desligado por padrão e ligado só em desenvolvimento via variável de ambiente.

### [HIGH] Escrita em várias etapas sem transação / dados órfãos (AP-11)
File: routes/report_routes.py:211-223
Description: `delete_category` apaga a categoria sem tratar as tasks que têm `category_id` apontando para ela — não há cascade, `SET NULL` nem validação de tasks dependentes antes da exclusão.
Impact: Tasks existentes ficam com uma referência a uma categoria inexistente (FK órfã); `GET /tasks` passa a devolver `category_name: None` silenciosamente, escondendo o problema em vez de impedir a exclusão ou tratar a referência.
Recommendation: Antes de apagar a categoria, limpar ou realocar `category_id` das tasks dependentes dentro da mesma transação, ou bloquear a exclusão se houver tasks vinculadas (PB-10).

### [MEDIUM] Queries N+1 (AP-12)
File: routes/task_routes.py:30-57, 273-287; routes/user_routes.py:22; routes/report_routes.py:53-68
Description: `get_tasks` faz `User.query.get`/`Category.query.get` dentro do loop sobre as tasks (linhas 42, 51); `get_users` acessa `len(u.tasks)` (relação lazy) dentro do loop de usuários; `task_stats` faz uma query `.count()` por status em vez de um `GROUP BY`; `summary_report` roda `Task.query.filter_by(user_id=u.id)` dentro do loop de usuários.
Impact: Cada listagem gera dezenas de queries extras ao banco (uma por task/usuário), degradando a performance proporcionalmente ao volume de dados.
Recommendation: Usar `joinedload`/`selectinload` para trazer relações de uma vez e `GROUP BY` para contagens agregadas (PB-09).

### [MEDIUM] Lógica duplicada (AP-13)
File: models/task.py:50-60 (não usado) vs. routes/task_routes.py:30-39, 71-80, 283-287; routes/user_routes.py:171-180; routes/report_routes.py:34-37, 132-135; listas de status/role: routes/task_routes.py:110, 177 vs. utils/helpers.py:75, 110 (não usado); e-mail: routes/user_routes.py:61, 106 vs. utils/helpers.py:19-23 (não usado)
Description: A regra "task está atrasada" é reescrita manualmente cinco vezes em vez de chamar `Task.is_overdue()`; a lista de status válidos e o regex de e-mail também são reescritos em vez de usar `utils.helpers.VALID_STATUSES`/`validate_email`, que já existem e nunca são chamados.
Impact: Uma mudança de regra (ex.: novo status) precisa ser replicada em 5+ lugares; divergência entre cópias é questão de tempo e já existe código morto fazendo esse papel sem ser aproveitado.
Recommendation: Centralizar cada regra num único ponto (model ou helper) e fazer todos os call sites chamarem essa única implementação (PB-06).

### [MEDIUM] Validação de entrada ausente (AP-14)
File: routes/report_routes.py:196-202; routes/task_routes.py:260-264
Description: `update_category` acessa `'name' in data` sem antes checar se `data` é `None` (diferente de todos os outros handlers PUT/POST do projeto, que fazem essa checagem); `search_tasks` converte `int(priority)` e `int(user_id)` vindos da query string sem tratar valor não numérico.
Impact: `PUT /categories/<id>` sem corpo JSON e `GET /tasks/search?priority=abc` derrubam a requisição com um erro não tratado (500 HTML do Flask) em vez de uma resposta de erro JSON previsível.
Recommendation: Validar presença e tipo de cada campo de entrada antes de usá-lo, replicando a checagem `if not data` e convertendo com tratamento de exceção (PB-12).

### [MEDIUM] Tratamento de erro não centralizado / erro engolido (AP-15)
File: routes/task_routes.py:62, 236; routes/report_routes.py:186, 207, 221; routes/user_routes.py:130, 149
Description: Cada handler repete seu próprio `try/except`, vários com `except:` genérico (captura até `KeyboardInterrupt`/`SystemExit`) que devolve sempre `'Erro interno'`/`'Erro ao deletar'` sem logar a causa real; não há `@app.errorhandler` global em app.py.
Impact: Bugs reais (ex.: erro de integridade do banco) ficam indistinguíveis de qualquer outra falha, dificultando debugging e potencialmente mascarando falhas de segurança.
Recommendation: Criar um error handler central (`@app.errorhandler`) e remover os `try/except` repetidos nos handlers (PB-08), tratando exceções específicas.

### [MEDIUM] Uso de API deprecated (AP-16)
File: ver seção "Deprecated APIs" abaixo
Description: Uso disseminado de `datetime.utcnow()` e de `Model.query.get(id)`.
Impact: Warnings de depreciação em runtime hoje (Python 3.14 e SQLAlchemy 2.x, confirmados no ambiente) e remoção completa em versões futuras, quebrando a aplicação sem aviso.
Recommendation: Substituir pelas APIs modernas indicadas na tabela (PB-11).

### [MEDIUM] Middleware inadequado (AP-18)
File: app.py:15
Description: `CORS(app)` é chamado sem nenhuma restrição de origem, liberando qualquer domínio a chamar a API; não existe middleware de autenticação — cada rota protegida precisaria implementar a checagem sozinha (e hoje nenhuma implementa, ver AP-06).
Impact: Qualquer site de terceiros pode fazer requisições autenticadas (via cookies/token do navegador) contra a API a partir do navegador da vítima.
Recommendation: Restringir `CORS` às origens conhecidas da aplicação e introduzir um middleware/decorator de autenticação aplicado nas rotas que precisam (PB-08).

### [LOW] Magic numbers / literais soltos (AP-19)
File: routes/task_routes.py:96-100, 113-114, 167-170, 182-183; routes/user_routes.py:64, 115; models/category.py:10; routes/report_routes.py:180
Description: Faixa de prioridade `1`/`5`, tamanho de título `3`/`200`, tamanho mínimo de senha `4` e cor padrão `'#000000'` aparecem como literais repetidos, enquanto `utils/helpers.py` já define `MIN_TITLE_LENGTH`, `MAX_TITLE_LENGTH`, `MIN_PASSWORD_LENGTH`, `DEFAULT_COLOR` sem uso.
Impact: Alterar uma regra de negócio simples (ex.: senha mínima de 6 caracteres) exige caçar cada literal espalhado pelo código.
Recommendation: Substituir os literais pelas constantes já existentes em `utils/helpers.py` (PB-12).

### [LOW] Nomes ruins (AP-20)
File: routes/report_routes.py:24-28
Description: As contagens por prioridade usam os nomes `p1`, `p2`, `p3`, `p4`, `p5` para variáveis que vivem bem além de um laço curto.
Impact: O código exige saber de cor a relação prioridade→rótulo (`critical`, `high`, `medium`...) para entender o que cada variável representa.
Recommendation: Renomear para nomes descritivos (`critical_count`, `high_count`, ...) ou derivar de um `GROUP BY priority` (PB-12).

### [LOW] `print` como log (AP-21)
File: routes/task_routes.py:149, 153, 219, 234; routes/user_routes.py:83, 89, 147; services/notification_service.py:21, 24
Description: Eventos de negócio e erros são registrados só com `print(...)`, sem nível, formato ou destino configurável.
Impact: Não há como filtrar por severidade nem redirecionar logs em produção; erros (linha 153, 89) se perdem junto com mensagens informativas no mesmo stream.
Recommendation: Trocar por um logger configurado (`logging`) com níveis apropriados (PB-05).

### [LOW] Código morto (AP-22)
File: app.py:7; routes/task_routes.py:7; routes/user_routes.py:6; services/notification_service.py:1-49; utils/helpers.py:19-116; models/task.py:38-48
Description: Imports nunca usados (`os, sys, json` em app.py e task_routes.py; `hashlib, json` em user_routes.py; `time` em task_routes.py); a classe `NotificationService` inteira nunca é instanciada; em `utils/helpers.py`, `validate_email`, `sanitize_string`, `generate_id`, `log_action`, `is_valid_color`, `process_task_data` e todas as constantes `VALID_*`/`DEFAULT_*` nunca são chamadas (inclusive `format_date`/`calculate_percentage`, importadas em report_routes.py mas nunca usadas); `Task.validate_status`/`validate_priority` nunca são chamados pelas rotas, que reimplementam a mesma checagem inline.
Impact: Base de código maior e mais confusa do que o necessário, com o risco de alguém reaproveitar um helper desatualizado por engano.
Recommendation: Remover o que não for usado após a refatoração, ou passar a chamar essas implementações nos pontos que hoje duplicam a lógica (PB-12).

## Deprecated APIs
- utils/helpers.py:38 — `datetime.utcnow()` → `datetime.now(timezone.utc)`
- models/task.py:15, 16 (×2), 52 — `datetime.utcnow()` (incl. `default=datetime.utcnow`/`onupdate=datetime.utcnow`) → `datetime.now(timezone.utc)`
- models/category.py:11 — `default=datetime.utcnow` → `default=lambda: datetime.now(timezone.utc)`
- models/user.py:14 — `default=datetime.utcnow` → `default=lambda: datetime.now(timezone.utc)`
- seed.py:66, 67, 69, 70, 74 — `datetime.utcnow()` → `datetime.now(timezone.utc)`
- services/notification_service.py:35 — `datetime.utcnow()` → `datetime.now(timezone.utc)`
- routes/task_routes.py:31, 72, 215, 285 — `datetime.utcnow()` → `datetime.now(timezone.utc)`
- routes/user_routes.py:172 — `datetime.utcnow()` → `datetime.now(timezone.utc)`
- routes/report_routes.py:35, 42, 45, 71, 133 — `datetime.utcnow()` → `datetime.now(timezone.utc)`
- routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227 — `Model.query.get(id)` → `db.session.get(Model, id)`
- routes/user_routes.py:29, 94, 136, 155 — `User.query.get(id)` → `db.session.get(User, id)`
- routes/report_routes.py:105, 192, 213 — `Model.query.get(id)` → `db.session.get(Model, id)`

================================
Total: 17 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
