# Skill `refactor-arch` — Auditoria e Refatoração Arquitetural

## A) Análise Manual

Problemas identificados lendo o código dos três projetos antes de construir a skill. Severidades segundo a escala do desafio (CRITICAL, HIGH, MEDIUM, LOW), ordenadas da mais grave para a mais leve.

### Projeto 1 — `code-smells-project` (Python/Flask, API de E-commerce)

| # | Severidade | Problema | Onde | Por que é relevante |
|---|---|---|---|---|
| 1 | CRITICAL | SQL Injection — SQL montado por concatenação de strings com dados da requisição | `models.py:28`, `47-50`, `57-61`, `68`, `92`, `109-111`, `126-129`, `140`, `148-166`, `174`, `279-281`, `289-297` | Qualquer campo vira comando SQL. No login (`models.py:109-111`), um e-mail `' OR '1'='1' --` entra com qualquer senha; na busca (`289-297`), o parâmetro `q` lê ou altera qualquer tabela. |
| 2 | CRITICAL | Credenciais hardcoded e expostas pela API | `app.py:7`; `controllers.py:286-289` | A `SECRET_KEY` está no código e o `/health` a devolve na resposta, junto com o caminho do banco e o modo debug: qualquer cliente obtém o segredo que assina sessões. |
| 3 | CRITICAL | Endpoints administrativos sem autenticação, com execução de SQL arbitrário | `app.py:47-57`, `59-78` | `POST /admin/query` executa qualquer SQL enviado e `POST /admin/reset-db` apaga todas as tabelas, sem nenhum controle de acesso. |
| 4 | CRITICAL | Senhas em texto puro, devolvidas nas listagens | `database.py:76-78`; `models.py:83`, `99`, `110`, `127-128` | As senhas são gravadas e comparadas sem hash, e `GET /usuarios` e `GET /usuarios/<id>` devolvem o campo `senha` de todos os usuários. |
| 5 | HIGH | Regra de negócio e efeitos colaterais dentro dos controllers | `controllers.py:43-54`, `208-210`, `247-250` | Validações de domínio (preço, estoque, categorias) e o disparo de notificações (e-mail, SMS, push) ficam presos ao handler HTTP: não são reutilizáveis nem testáveis isoladamente. |
| 6 | HIGH | Estado global mutável — conexão única compartilhada entre threads | `database.py:4`, `7-10` | `db_connection` global com `check_same_thread=False` é usada por todas as requisições ao mesmo tempo, sem injeção de dependência: concorrência insegura e acoplamento de todos os módulos ao `get_db()`. |
| 7 | HIGH | Debug ativo e servidor exposto em todas as interfaces | `app.py:8`, `88` | `debug=True` com `host="0.0.0.0"` liga o debugger interativo do Werkzeug, que permite executar código no servidor a partir de uma página de erro. |
| 8 | MEDIUM | Queries N+1 na listagem de pedidos | `models.py:186-199`, `219-231` | Para cada pedido, uma query de itens; para cada item, mais uma query de produto. O custo cresce com o número de pedidos × itens. |
| 9 | MEDIUM | Código duplicado | `models.py:171-201` × `203-233`; `models.py:12-21`, `31-40`, `304-313`; `controllers.py:28-50` × `72-90` | As duas listagens de pedidos são idênticas exceto pelo `WHERE`; o mapeamento de produto e as validações de criar/atualizar são copiados. Uma correção precisa ser feita em vários lugares. |
| 10 | MEDIUM | Validação ausente ou inconsistente nas rotas | `controllers.py:85`, `169-170`, `239-240` | A atualização de produto não valida a categoria (a criação valida); login e troca de status sem corpo JSON caem em `AttributeError` e respondem 500 em vez de 400. |
| 11 | MEDIUM | Tratamento de erro espalhado e vazando detalhes internos | `controllers.py:10-12`, `21-22`, `60-62` (padrão repetido em todos os handlers); `app.py:77-78` | Cada handler tem seu `try/except` devolvendo `str(e)` ao cliente: não há tratamento centralizado e mensagens do banco chegam à resposta. |
| 12 | LOW | Magic numbers e listas soltas | `models.py:257-262`; `controllers.py:47-52`, `242` | Faixas e percentuais de desconto, limites de nome, categorias e status válidos estão como literais no meio do código, sem nome nem ponto único de mudança. |
| 13 | LOW | `print` no lugar de logging | `controllers.py:8`, `57`, `161`, `179`, `182`, `208-210`, `219` | Sem nível nem formato, não dá para filtrar; ainda registra e-mails de usuários em claro. |
| 14 | LOW | Imports não usados e nome que sombreia built-in | `models.py:2`; `database.py:2`; `controllers.py:56`, `160` | `sqlite3` e `os` importados sem uso; a variável `id` sobrescreve a função nativa. Ruído que atrapalha a leitura. |

### Projeto 2 — `ecommerce-api-legacy` (Node.js/Express, LMS API com checkout)

| # | Severidade | Problema | Onde | Por que é relevante |
|---|---|---|---|---|
| 1 | CRITICAL | Credenciais hardcoded | `src/utils.js:2-5` | Usuário e senha do banco, chave de produção do gateway de pagamento (`pk_live_...`) e usuário SMTP no código-fonte: vazam junto com o repositório. |
| 2 | CRITICAL | Número do cartão e chave do gateway impressos no log | `src/AppManager.js:45` | Cada checkout grava o cartão completo e a chave de pagamento na saída do processo — dado sensível exposto a quem lê logs. |
| 3 | CRITICAL | God Class — `AppManager` concentra tudo | `src/AppManager.js:4-139` | A mesma classe cria a conexão, define o schema e o seed (`10-23`), registra as rotas e executa a regra de checkout, pagamento, auditoria e relatório (`25-137`). Nenhuma parte é testável isoladamente. |
| 4 | CRITICAL | Hash de senha inseguro e senha padrão | `src/utils.js:17-23`; `src/AppManager.js:68` | `badCrypto` só repete os 2 primeiros caracteres do base64 da senha: é reversível e colide facilmente. Quando a senha não vem, o usuário é criado com `"123456"`. |
| 5 | HIGH | Endpoints administrativos sem autenticação | `src/AppManager.js:80`, `131` | O relatório financeiro e a exclusão de usuários respondem a qualquer cliente. |
| 6 | HIGH | Regra de negócio no handler e checkout sem transação | `src/AppManager.js:46`, `50-63` | A aprovação do pagamento é decidida dentro da rota; matrícula, pagamento e auditoria são gravados em callbacks separados sem transação — uma falha no meio deixa matrícula sem pagamento. |
| 7 | HIGH | Estado global mutável compartilhado | `src/utils.js:9-15`, `25` | `globalCache` e `totalRevenue` são variáveis de módulo exportadas e alteradas por qualquer chamador; `totalRevenue` é exportado por valor e nunca reflete a receita real. |
| 8 | HIGH | Exclusão de usuário deixa dados órfãos | `src/AppManager.js:131-136` | Remove o usuário e mantém matrículas e pagamentos apontando para ele — a própria resposta admite isso. |
| 9 | MEDIUM | N+1 e callbacks aninhados no relatório financeiro | `src/AppManager.js:89-125` | Uma query de matrículas por curso e mais duas (usuário e pagamento) por matrícula; a contagem manual de pendências deixa a ordem do resultado variar entre chamadas (observado na execução). |
| 10 | MEDIUM | Erros do banco ignorados | `src/AppManager.js:57`, `92-93`, `104`, `106`, `133` | O `err` dos callbacks é descartado; se a query de matrículas falha, `enrollments.length` derruba o processo. Sem tratamento centralizado de erro. |
| 11 | MEDIUM | Validação de entrada mínima | `src/AppManager.js:35` | O checkout só verifica presença de campos: e-mail, id do curso e cartão não têm formato nem tipo validados. |
| 12 | LOW | Nomes de variáveis crípticos | `src/AppManager.js:29-33`; `src/utils.js:17` | `u`, `e`, `p`, `cid`, `cc` e `badCrypto` não dizem o que guardam ou fazem. |
| 13 | LOW | Magic numbers | `src/utils.js:6`, `19-22` | Porta fixa no código e os literais `10000`, `2` e `10` do "hash" sem explicação. |
| 14 | LOW | Mistura de `self`/`this` e `function`/arrow | `src/AppManager.js:26`, `50-54`, `69` | Usa `const self = this` e `function` só para obter `this.lastID`, alternando estilos de escopo no mesmo fluxo — difícil de acompanhar. |

### Projeto 3 — `task-manager-api` (Python/Flask, API de Task Manager)

| # | Severidade | Problema | Onde | Por que é relevante |
|---|---|---|---|---|
| 1 | CRITICAL | Credenciais hardcoded | `app.py:13`; `services/notification_service.py:7-10` | `SECRET_KEY` e usuário/senha do SMTP no código-fonte. |
| 2 | CRITICAL | Hash de senha com MD5 sem salt | `models/user.py:29`, `32` | MD5 é quebrado por tabelas prontas em segundos; senhas iguais geram o mesmo hash. |
| 3 | CRITICAL | Hash da senha devolvido pela API | `models/user.py:21`; `routes/user_routes.py:33`, `85`, `129`, `209` | `to_dict()` inclui `password`, e é usado em consulta, criação, atualização e login — o hash vaza em toda resposta de usuário. |
| 4 | CRITICAL | Sem autenticação nem autorização; token falso e escalada de privilégio | `routes/user_routes.py:52`, `71-72`, `119-122`, `210` | O login devolve `fake-jwt-token-<id>`, nenhuma rota exige token, e qualquer cliente cria ou promove usuários a `admin` mandando `role` no corpo. |
| 5 | HIGH | Regra de negócio nas rotas; camada de serviço existe mas não é usada | `routes/task_routes.py:85-154`, `156-223`; `routes/report_routes.py:12-101`; `services/notification_service.py:4` | Validação, montagem de entidades e cálculo dos relatórios estão nos handlers. `NotificationService`, `process_task_data` e `Task.is_overdue` existem e nunca são chamados: a separação em pastas não reflete separação de responsabilidades. |
| 6 | HIGH | Debug ativo e servidor exposto em todas as interfaces | `app.py:34` | `debug=True` com `host='0.0.0.0'` liga o debugger interativo do Werkzeug, que permite executar código no servidor. |
| 7 | MEDIUM | APIs deprecated | `Query.get()`: `routes/task_routes.py:42`, `51`, `67`, `117`, `122`, `158`, `188`, `195`, `227`; `routes/user_routes.py:29`, `94`, `136`, `155`; `routes/report_routes.py:105`, `192`, `213`. `datetime.utcnow()`: `models/task.py:15-16`, `52`; `models/user.py:14`; `models/category.py:11`; `routes/task_routes.py:31`, `215`; `utils/helpers.py:38` | Com SQLAlchemy 2.x, `Query.get()` emite `LegacyAPIWarning` (substituto: `db.session.get(Model, id)`); `datetime.utcnow()` é deprecated desde o Python 3.12 (substituto: `datetime.now(timezone.utc)`). Ambos confirmados rodando o projeto. |
| 8 | MEDIUM | Queries N+1 | `routes/task_routes.py:41-57`; `routes/user_routes.py:22`; `routes/report_routes.py:55-56`, `163` | Uma query de usuário e outra de categoria por task; uma por usuário e uma por categoria nos relatórios e listagens. |
| 9 | MEDIUM | Lógica duplicada | regra de atraso em `routes/task_routes.py:30-39`, `71-80`, `283-287`, `routes/user_routes.py:171-180`, `routes/report_routes.py:33-36`, `132-135` (já existe em `models/task.py:50-60`); validação de task em `routes/task_routes.py:92-114` × `166-184` (já existe em `utils/helpers.py:57-108`) | A mesma regra escrita seis vezes; qualquer mudança no conceito de "atrasada" precisa ser replicada. |
| 10 | MEDIUM | `except` genérico engolindo erros e sem tratamento centralizado | `routes/task_routes.py:62`, `137`, `204`, `236`; `routes/user_routes.py:130`, `149`; `routes/report_routes.py:186`, `207`, `221`; `utils/helpers.py:46`, `49`, `88` | `except:` sem tipo esconde a causa real (inclusive erros de programação) e cada rota trata erro do seu jeito. |
| 11 | MEDIUM | Validação ausente | `routes/task_routes.py:113`, `182`, `261`, `264`; `routes/report_routes.py:196-202` | Prioridade em texto causa `TypeError` e resposta 500; filtros da busca com valor não numérico causam `ValueError`; atualizar categoria sem corpo quebra e a cor não é validada (embora `is_valid_color` exista). |
| 12 | LOW | Imports não usados | `app.py:7`; `routes/task_routes.py:7`; `routes/user_routes.py:6`; `utils/helpers.py:3-7`; `models/task.py:3` | `os`, `sys`, `json`, `time`, `math`, `hashlib` importados sem uso. |
| 13 | LOW | Magic numbers, mesmo com constantes definidas | `routes/task_routes.py:96-114`; `routes/user_routes.py:64`, `115`; `routes/report_routes.py:180` × `utils/helpers.py:110-116` | Limites de título, prioridade, senha mínima e cor padrão repetidos como literais, enquanto as constantes de `helpers.py` não são usadas. |
| 14 | LOW | Condicionais verbosas para retornar booleano e `print` como log | `models/task.py:38-48`; `models/user.py:34-38`; `routes/task_routes.py:149`, `219`, `234` | `if x: return True else: return False` em vez de retornar a expressão; `print` sem nível nem formato. |

## B) Construção da Skill

### Estrutura

A skill fica em `.claude/skills/refactor-arch/`, copiada idêntica para dentro dos três projetos:

```
refactor-arch/
├── SKILL.md                          # 137 linhas — orquestra as 3 fases
└── references/
    ├── project-analysis.md           # Fase 1: como detectar linguagem, framework, banco, domínio, arquitetura e rotas
    ├── anti-patterns-catalog.md      # Fase 2: 22 anti-patterns com severidade e sinais de detecção
    ├── report-template.md            # Fase 2: formato exato do relatório, regras e exemplos bom/ruim
    ├── mvc-guidelines.md             # Fase 3: camadas, estrutura-alvo, contrato e correções que o mudam, checklist
    └── refactoring-playbook.md       # Fase 3: 14 transformações (PB-01..PB-14) com código antes/depois
```

**Decisões de design:**

- **`SKILL.md` curto e procedural.** Ele só diz *o que* fazer em cada fase e *qual referência ler*. O conhecimento de domínio (o que é um anti-pattern, como corrigir, qual o formato) fica nos arquivos de referência, carregados quando a fase precisa deles. Isso mantém o `SKILL.md` bem abaixo do limite recomendado de 500 linhas e deixa cada referência editável sem mexer no fluxo.
- **`disable-model-invocation: true`.** A skill reescreve o projeto inteiro; ela só roda quando chamada explicitamente com `/refactor-arch`, nunca por iniciativa do modelo.
- **Fases 1 e 2 são somente leitura.** A regra geral proíbe criar, editar ou apagar arquivos antes da confirmação. A Fase 2 termina com a pergunta `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]` e para.
- **Catálogo ligado ao playbook.** Cada anti-pattern (`AP-xx`) aponta para a transformação que o corrige (`PB-xx`). O relatório cita o AP, e a Fase 3 aplica o PB correspondente.
- **Segurança vence preservação.** O `mvc-guidelines.md` preserva o contrato (rotas, métodos, status, formato do corpo) em tudo que não for a própria falha. As mudanças obrigatórias são fechadas em uma tabela: remover execução de SQL livre, nível de acesso declarado em toda rota (pública, própria ou admin), token assinado no lugar de token falso, nenhuma senha no código, remover dado sensível e trocar 500 por 400. Tudo o que mudar sai listado em `Contract changes`.
- **Recomendação aplicada por inteiro.** Antes de refatorar, a Fase 3 quebra a recomendação de cada CRITICAL e HIGH em itens verificáveis e, no fim, aponta o arquivo e a linha que cumpre cada um. Nenhum deles pode ficar como remanescente.
- **Validação por linha de base.** Antes de mexer no código, a Fase 3 sobe a aplicação original e chama todos os endpoints do mapa da Fase 1, mais uma rota inexistente (404) e um método não suportado (405). Depois da refatoração, repete as mesmas chamadas (as protegidas, com o token do admin de teste) e compara, e roda testes negativos (401, 403, 404 e 400).

### Anti-patterns do catálogo

São 22, escolhidos a partir da análise manual (seção A) e generalizados para valer em qualquer backend:

| Severidade | Anti-patterns | Por que entraram |
|---|---|---|
| CRITICAL (6) | AP-01 segredos hardcoded · AP-02 SQL injection · AP-03 God class/file · AP-04 senha insegura · AP-05 exposição de dado sensível · AP-06 endpoint perigoso sem autenticação | Apareceram nos três projetos com impacto direto de segurança ou bloqueio de manutenção. |
| HIGH (5) | AP-07 regra de negócio no controller · AP-08 estado global mutável · AP-09 acoplamento sem injeção · AP-10 configuração insegura de runtime · AP-11 escrita sem transação / órfãos | Violações de MVC/SOLID que impedem testar e evoluir, e falhas de integridade de dados. |
| MEDIUM (7) | AP-12 N+1 · AP-13 duplicação · AP-14 validação ausente · AP-15 erro não centralizado · AP-16 API deprecated · AP-17 callback hell · AP-18 middleware inadequado | Performance, consistência e robustez. AP-16 é exigência do desafio; AP-17 veio do projeto Node, onde a ordem do relatório variava entre chamadas. |
| LOW (4) | AP-19 magic numbers · AP-20 nomes ruins · AP-21 print/console.log como log · AP-22 código morto | Legibilidade; o projeto 3 tem uma camada inteira de serviço e utilitários nunca chamada. |

Cada entrada tem **sinais de detecção** (o que procurar no código), exemplos em Python e em Node e, quando cabe, o que *não* é o anti-pattern (por exemplo, SQL com placeholder não é AP-02). O AP-16 traz uma tabela de APIs deprecated por stack e versão (Python, SQLAlchemy, Flask, Node, Express), com o equivalente moderno.

### Como a skill ficou agnóstica de tecnologia

- **Detecção pelo manifesto e pelo código.** O `project-analysis.md` diz onde procurar (`requirements.txt`, `package.json`, `pom.xml`, `go.mod`…), como confirmar o framework pelo uso real (`Flask(__name__)`, `express()`), como achar o banco e o entry point e como montar o mapa de rotas.
- **Sinais em vez de nomes de arquivo.** O catálogo descreve o padrão (por exemplo, "SQL montado por concatenação com dado externo"), não um arquivo específico, e dá exemplos nas duas stacks.
- **Estrutura-alvo por stack, regra única.** O `mvc-guidelines.md` define as camadas uma vez e mostra a estrutura equivalente para Flask e para Express. Também diz como adaptar ao nível de organização que o projeto já tem: um projeto plano ganha `src/`; um projeto com pastas parciais mantém as pastas e ganha as camadas que faltam.
- **Validação pelo próprio projeto.** A skill usa o comando de start do projeto (`python app.py`, `npm start`) e `curl`. Se a porta padrão estiver ocupada, escolhe outra porta e não encerra o processo de terceiros.

### Desafios e como foram resolvidos

| Desafio | Solução |
|---|---|
| Na primeira execução do projeto 1, o handler genérico de erro (`@app.errorhandler(Exception)`) transformava rota inexistente e método não suportado em 500. A skill não percebeu porque só testava as rotas do mapa. | O exemplo PB-08 passou a devolver `HTTPException` intacta; o `mvc-guidelines.md` ganhou a regra "404/405 continuam com o status original"; a linha de base passou a incluir uma rota inexistente e um método não suportado. |
| Corrigir endpoint perigoso muda o contrato da API e pode impedir quem avalia de reproduzir a validação. | O PB-14 e a seção 4 do `mvc-guidelines.md` fecham as mudanças permitidas: o SQL livre é removido e as rotas administrativas exigem autenticação com papel de admin. O seed cria as credenciais de teste e o README de cada projeto as documenta. |
| Proteger só as rotas administrativas não basta: um `PUT /users/<id>` anônimo permite trocar a senha do admin. | Toda rota tem nível de acesso declarado e, na dúvida, exige login. Recursos de um usuário são do próprio ou do admin. |
| Senha de teste com valor padrão continua sendo senha no código. | O seed lê as senhas do ambiente; sem elas, usa um valor aleatório. Os valores de teste ficam no README e no `.env.example`. |
| A recomendação de um finding costuma ter várias partes, e é fácil cumprir só a principal. | A Fase 3 quebra cada recomendação em itens verificáveis, com regras explícitas: todo `DELETE` é de admin, tipo de senha inválido responde 400 e serviço sem credencial não abre conexão. Testes negativos confirmam. |
| O template dizia que o relatório "é salvo em `reports/`", e a skill tentou criar a pasta durante a Fase 2 (somente leitura). | O template passou a dizer que a skill só imprime o relatório; quem salva o arquivo é o usuário. |
| A lista de API deprecated do projeto 3 citava linhas com `.all()` e `filter_by()` como se fossem `Query.get()`. | Regra nova no AP-16 e no template: só entra a linha que contém a chamada exata. Na execução seguinte, as 16 linhas de `Query.get()` e as 22 de `utcnow()` foram conferidas uma a uma. |
| Porta padrão ocupada (3000 por um container Docker, 5000 por um processo esquecido) durante a validação. | A skill usa outra porta via variável de ambiente e nunca encerra processo que não abriu. |

## C) Resultados

### Resumo das auditorias

| Projeto | Stack | CRITICAL | HIGH | MEDIUM | LOW | Total | Itens da análise manual encontrados |
|---|---|---|---|---|---|---|---|
| 1 — `code-smells-project` | Python + Flask 3.1.1 | 6 | 5 | 5 | 4 | 20 | 14 de 14 |
| 2 — `ecommerce-api-legacy` | Node.js + Express ^4.18.2 | 5 | 4 | 5 | 4 | 18 | 13 de 14 |
| 3 — `task-manager-api` | Python + Flask 3.0.0 | 4 | 3 | 6 | 4 | 17 | 14 de 14 |

Relatórios completos em [`reports/`](reports/). Só o projeto 3 usa API deprecated (`Query.get()` do SQLAlchemy 2.x e `datetime.utcnow()` do Python 3.12+); nos projetos 1 e 2 o relatório informa que não encontrou nenhum uso.

O item da análise manual que a skill não reportou foi, no projeto 2, a mistura de `self`/`this` e `function`/arrow (estilo, LOW). Todos os CRITICAL e HIGH da análise manual foram encontrados.

### Estrutura antes e depois

**Projeto 1 — `code-smells-project`** (plano → `src/` em camadas)

```
ANTES                          DEPOIS
app.py                         app.py                  # entry point fino
controllers.py                 .env.example
database.py                    src/
models.py                      ├── app.py              # create_app (composition root)
                               ├── config/settings.py
                               ├── database.py         # conexão por requisição, schema e seed
                               ├── models/             # produto, usuario, pedido, relatorio, admin, health
                               ├── services/           # token e notificação
                               ├── controllers/        # um por recurso
                               ├── views/              # Blueprints por recurso
                               ├── middlewares/        # auth, errors, error_handler
                               └── utils/validators.py
```

**Projeto 2 — `ecommerce-api-legacy`** (God Class → camadas)

```
ANTES                          DEPOIS
src/app.js                     .env.example
src/AppManager.js              src/
src/utils.js                   ├── app.js              # composition root
                               ├── config/settings.js
                               ├── database.js
                               ├── models/             # user, course, enrollment, payment, auditLog, report
                               ├── services/           # auth, checkout, report, user
                               ├── controllers/        # auth, checkout, report, user
                               ├── views/              # auth, checkout, admin
                               └── middlewares/        # requireAdmin, errorHandler, asyncHandler
```

**Projeto 3 — `task-manager-api`** (pastas parciais → camadas completas, mantendo as pastas existentes)

```
ANTES                          DEPOIS
app.py                         app.py                  # create_app
database.py                    database.py
seed.py                        seed.py
models/  task, user, category  .env.example
routes/  task, user, report    config/settings.py
services/notification_service  models/      task, user, category
utils/helpers.py               controllers/ task, user, category, report
                               services/    token_service, notification_service
                               routes/      task, user, category, report (só ligam rota → controller)
                               middlewares/ auth, error_handler
                               utils/       helpers.py
```

No projeto 3, o `notification_service.py` nunca era chamado; a skill passou a usá-lo na criação de task, sem abrir conexão SMTP quando não há credencial configurada.

### Checklist de validação

| Item | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| **Fase 1** — Linguagem detectada corretamente | ✅ Python | ✅ JavaScript (Node.js) | ✅ Python |
| Framework detectado corretamente | ✅ Flask 3.1.1 | ✅ Express ^4.18.2 | ✅ Flask 3.0.0 |
| Domínio descrito corretamente | ✅ E-commerce | ✅ LMS com checkout | ✅ Task Manager |
| Número de arquivos condiz com a realidade | ✅ 4 | ✅ 3 | ✅ 15 |
| **Fase 2** — Relatório segue o template | ✅ | ✅ | ✅ |
| Cada finding com arquivo e linhas exatos | ✅ | ✅ | ✅ |
| Findings ordenados CRITICAL → LOW | ✅ | ✅ | ✅ |
| Mínimo de 5 findings | ✅ 20 | ✅ 18 | ✅ 17 |
| Detecção de APIs deprecated | ✅ nenhuma | ✅ nenhuma | ✅ `Query.get()`, `utcnow()` |
| Pausa e pede confirmação antes da Fase 3 | ✅ | ✅ | ✅ |
| **Fase 3** — Estrutura segue MVC | ✅ | ✅ | ✅ |
| Configuração extraída (sem hardcoded) | ✅ | ✅ | ✅ |
| Models abstraem os dados | ✅ | ✅ | ✅ |
| Views/Routes separadas | ✅ | ✅ | ✅ |
| Controllers concentram o fluxo | ✅ | ✅ | ✅ |
| Error handling centralizado | ✅ | ✅ | ✅ |
| Entry point claro | ✅ | ✅ | ✅ |
| Aplicação inicia sem erros | ✅ | ✅ | ✅ |
| Endpoints preservados respondem (protegidos, com token de admin) | ✅ | ✅ | ✅ |
| Rotas não públicas: 401 sem token, 403 sem permissão | ✅ | ✅ | ✅ |
| Nenhuma senha no código | ✅ | ✅ | ✅ |
| Nenhum CRITICAL ou HIGH remanescente | ✅ | ✅ | ✅ |
| Bateria fora da skill | ✅ 64/64 | ✅ 21/21 | ✅ 80/80 |

### Logs: aplicações rodando após a refatoração

Além da validação da própria skill, cada projeto passou por uma bateria de chamadas HTTP feita fora dela, com banco novo. Abaixo, o status recebido em cada verificação. Nas rotas de leitura também se conferiu que nenhuma resposta traz senha, hash ou segredo.

**Projeto 1**

```
ok   público GET /: 200 (esperado 200)
ok   público GET /health: 200 (esperado 200)
ok   público GET /produtos: 200 (esperado 200)
ok   público GET /produtos/1: 200 (esperado 200)
ok   público GET /produtos/busca?q=a: 200 (esperado 200)
ok   sem token POST /produtos: 401 (esperado 401)
ok   sem token PUT /produtos/1: 401 (esperado 401)
ok   sem token DELETE /produtos/1: 401 (esperado 401)
ok   sem token POST /pedidos: 401 (esperado 401)
ok   sem token GET /pedidos: 401 (esperado 401)
ok   sem token GET /pedidos/usuario/2: 401 (esperado 401)
ok   sem token PUT /pedidos/1/status: 401 (esperado 401)
ok   sem token GET /usuarios: 401 (esperado 401)
ok   sem token GET /usuarios/1: 401 (esperado 401)
ok   sem token GET /relatorios/vendas: 401 (esperado 401)
ok   sem token POST /admin/reset-db: 401 (esperado 401)
ok   login admin: 200 (esperado 200)
ok   login cliente: 200 (esperado 200)
ok   login com injeção SQL: 401 (esperado 401)
ok   admin/query removido: 404 (esperado 404)
ok   relatório anônimo: 401 (esperado 401)
ok   reset anônimo: 401 (esperado 401)
ok   relatório falso: 401 (esperado 401)
ok   reset falso: 401 (esperado 401)
ok   relatório cliente: 403 (esperado 403)
ok   reset cliente: 403 (esperado 403)
ok   relatório admin: 200 (esperado 200)
ok   admin GET /usuarios: 200 (esperado 200)
ok   admin GET /usuarios/1: 200 (esperado 200)
ok   admin GET /pedidos: 200 (esperado 200)
ok   admin GET /produtos: 200 (esperado 200)
ok   admin GET /health: 200 (esperado 200)
ok   cliente lista usuários: 403 (esperado 403)
ok   cliente lista pedidos: 403 (esperado 403)
ok   cliente vê outro perfil: 403 (esperado 403)
ok   cliente vê o próprio perfil: 200 (esperado 200)
ok   cliente vê pedidos de outro: 403 (esperado 403)
ok   cliente vê os próprios pedidos: 200 (esperado 200)
ok   cliente pede em nome de outro: 403 (esperado 403)
ok   cliente pede para si: 201 (esperado 201)
ok   cliente POST /produtos: 403 (esperado 403)
ok   cliente PUT /produtos/1: 403 (esperado 403)
ok   cliente PUT /pedidos/1/status: 403 (esperado 403)
ok   usuário sem senha: 400 (esperado 400)
ok   usuário com tipo admin: 201 (esperado 201)
ok   login B: 200 (esperado 200)
ok   B continua não-admin: 403 (esperado 403)
ok   produto criar: 201 (esperado 201)
ok   produto atualizar: 200 (esperado 200)
ok   pedido criar: 201 (esperado 201)
ok   pedido status: 200 (esperado 200)
ok   produto deletar anônimo: 401 (esperado 401)
ok   produto deletar cliente: 403 (esperado 403)
ok   produto deletar admin: 200 (esperado 200)
ok   usuário senha numérica: 400 (esperado 400)
ok   login senha numérica: 400 (esperado (400, 401))
ok   rota inexistente: 404 (esperado 404)
ok   método errado: 405 (esperado 405)
ok   reset admin: 200 (esperado 200)
```

**Projeto 2**

```
ok   checkout novo: 200 (esperado 200)
ok   novo sem senha: 400 (esperado 400)
ok   existente sem senha: 401 (esperado (400, 401))
ok   existente senha errada: 401 (esperado 401)
ok   cartão recusado: 400 (esperado 400)
ok   sem cartão: 400 (esperado 400)
ok   curso inexistente: 404 (esperado 404)
ok   senha não-texto: 400 (esperado 400)
ok   role no corpo: 200 (esperado 200)
ok   login admin: 200 (esperado 200)
ok   login user: 200 (esperado 200)
ok   login do role=admin: 200 (esperado 200)
ok   role=admin ignorado: 403 (esperado 403)
ok   relatório anônimo: 401 (esperado 401)
ok   delete anônimo: 401 (esperado 401)
ok   relatório falso: 401 (esperado 401)
ok   delete falso: 401 (esperado 401)
ok   relatório user: 403 (esperado 403)
ok   delete user: 403 (esperado 403)
ok   relatório admin: 200 (esperado 200)
ok   delete admin: 200 (esperado 200)
```

**Projeto 3**

```
ok   público GET /: 200 (esperado 200)
ok   público GET /health: 200 (esperado 200)
ok   público GET /categories: 200 (esperado 200)
ok   sem token GET /tasks: 401 (esperado 401)
ok   sem token GET /tasks/1: 401 (esperado 401)
ok   sem token POST /tasks: 401 (esperado 401)
ok   sem token PUT /tasks/1: 401 (esperado 401)
ok   sem token DELETE /tasks/1: 401 (esperado 401)
ok   sem token GET /tasks/search?q=a: 401 (esperado 401)
ok   sem token GET /tasks/stats: 401 (esperado 401)
ok   sem token GET /users: 401 (esperado 401)
ok   sem token GET /users/1: 401 (esperado 401)
ok   sem token GET /users/1/tasks: 401 (esperado 401)
ok   sem token PUT /users/1: 401 (esperado 401)
ok   sem token DELETE /users/1: 401 (esperado 401)
ok   sem token POST /categories: 401 (esperado 401)
ok   sem token PUT /categories/1: 401 (esperado 401)
ok   sem token DELETE /categories/1: 401 (esperado 401)
ok   sem token GET /reports/summary: 401 (esperado 401)
ok   sem token GET /reports/user/1: 401 (esperado 401)
ok   anônimo troca senha do admin: 401 (esperado 401)
ok   user troca senha do admin: 403 (esperado 403)
ok   anônimo rebaixa admin: 401 (esperado 401)
ok   user pede role admin em si: 200 (esperado 200)
ok   role da maria: user (esperado user)
ok   anônimo cria admin: 201 (esperado 201)
ok   role criado: user (esperado user)
ok   usuário sem senha: 400 (esperado 400)
ok   delete user anônimo: 401 (esperado 401)
ok   reports/summary anônimo: 401 (esperado 401)
ok   delete user falso: 401 (esperado 401)
ok   reports/summary falso: 401 (esperado 401)
ok   delete user user: 403 (esperado 403)
ok   reports/summary user: 403 (esperado 403)
ok   reports/summary admin: 200 (esperado 200)
ok   reports/user admin: 200 (esperado 200)
ok   admin GET /tasks: 200 (esperado 200)
ok   admin GET /tasks/1: 200 (esperado 200)
ok   admin GET /tasks/search?q=a: 200 (esperado 200)
ok   admin GET /tasks/stats: 200 (esperado 200)
ok   admin GET /users: 200 (esperado 200)
ok   admin GET /users/1: 200 (esperado 200)
ok   admin GET /users/1/tasks: 200 (esperado 200)
ok   user só lista as próprias: [2] (esperado [2])
ok   user só busca as próprias: [2] (esperado [2])
ok   stats do user: 3 (esperado 3)
ok   user vê task de outro: 403 (esperado 403)
ok   user edita task de outro: 403 (esperado 403)
ok   user vê outro usuário: 403 (esperado 403)
ok   user vê tasks de outro: 403 (esperado 403)
ok   user lista usuários: 403 (esperado 403)
ok   user vê o próprio perfil: 200 (esperado 200)
ok   user cria task: 201 (esperado 201)
ok   dono da task criada: 2 (esperado 2)
ok   user cria task para outro: 403 (esperado 403)
ok   user passa a própria task a outro: 403 (esperado 403)
ok   user edita a própria task: 200 (esperado 200)
ok   user cria categoria: 403 (esperado 403)
ok   user edita categoria: 403 (esperado 403)
ok   prioridade texto: 400 (esperado 400)
ok   task criar: 201 (esperado 201)
ok   task atualizar: 200 (esperado 200)
ok   task deletar anônimo: 401 (esperado 401)
ok   task deletar user: 403 (esperado 403)
ok   task deletar admin: 200 (esperado 200)
ok   categoria criar: 201 (esperado 201)
ok   categoria atualizar: 200 (esperado 200)
ok   categoria deletar anônimo: 401 (esperado 401)
ok   categoria deletar admin: 200 (esperado 200)
ok   usuário senha numérica: 400 (esperado 400)
ok   login senha numérica: 401 (esperado (400, 401))
ok   rota inexistente: 404 (esperado 404)
ok   delete admin: 200 (esperado 200)
```

**Mudanças de contrato** (correções de CRITICAL e HIGH):

- **Nos três:** só as rotas públicas respondem sem token (401); sem permissão, 403; senha ausente ou que não é texto responde 400; o login devolve token assinado e com expiração; nenhuma senha fica no código.
- **Projeto 1:** `POST /admin/query` foi removido (404); escrita de catálogo, status de pedido e listagens de usuários e pedidos são de admin; perfil e pedidos são do próprio usuário ou do admin; `senha`, `secret_key`, `debug` e `db_path` saíram das respostas; excluir produto que tem pedidos responde 400.
- **Projeto 2:** `POST /api/login` é novo, assim como o usuário admin do seed; o checkout de um usuário existente confere a senha; a ordem do relatório financeiro passou a ser fixa; excluir usuário remove também matrículas e pagamentos.
- **Projeto 3:** `password` saiu das respostas; o token falso deixou de existir; cada usuário vê e altera só o próprio perfil e as próprias tasks; categorias, listagem de usuários e relatórios são de admin; excluir categoria desvincula as tasks.

O controle de acesso por nível e a retirada das senhas do seed foram ajustados manualmente depois da última execução da skill; as regras correspondentes foram incorporadas à skill, que não foi executada de novo.

### Comportamento da skill em stacks diferentes

- **Flask plano (projeto 1):** criou `src/` com Blueprints por recurso, conexão por requisição em `flask.g` e queries parametrizadas. Por não haver ORM, não reportou API deprecated, e isso estava correto.
- **Express (projeto 2):** quebrou a God Class em models, services e controllers; trocou os callbacks aninhados por funções assíncronas com um `asyncHandler` que leva qualquer erro ao handler central. Manteve o 404 padrão do Express para método não suportado (o original também não dá 405).
- **Flask com camadas parciais (projeto 3):** não criou `src/`; manteve `models/`, `routes/`, `services/` e `utils/` e acrescentou `config/`, `controllers/` e `middlewares/`. Foi o único projeto com API deprecated, e a skill trocou todas as ocorrências.
- Sem biblioteca nova para autenticação: `itsdangerous` (que vem com o Flask) nos projetos Python e `crypto` do Node no projeto 2.
- Nos três, a Fase 1 identificou stack, domínio e todas as rotas; a Fase 2 parou na pergunta; a Fase 3 registrou a linha de base antes de alterar o código.

## D) Como Executar

### Pré-requisitos

- [Claude Code](https://code.claude.com) instalado e autenticado (`claude auth status`).
- Python 3.12 ou superior (usado: 3.14) para os projetos 1 e 3.
- Node.js 18 ou superior (usado: 22) para o projeto 2.

Nenhuma variável é obrigatória para subir os projetos. Para **entrar** nas contas de teste, defina `ADMIN_SEED_PASSWORD` e `USER_SEED_PASSWORD` antes do primeiro boot (no projeto 3, antes do `seed.py`). O `.env.example` de cada projeto lista as variáveis aceitas.

### Executar a skill

A skill já está em `.claude/skills/refactor-arch/` dentro de cada projeto. Em cada pasta:

```bash
cd code-smells-project        # ou ecommerce-api-legacy, ou task-manager-api
claude "/refactor-arch"
```

A skill imprime a análise (Fase 1) e o relatório (Fase 2) e pergunta `Proceed with refactoring (Phase 3)? [y/n]`. Responda `y` para refatorar. O relatório da Fase 2 é o conteúdo de `reports/audit-project-<n>.md`.

Para rodar sem interação, como nas execuções registradas aqui:

```bash
claude -p "/refactor-arch" --session-id <uuid>     # Fases 1 e 2
claude -p "y" --resume <uuid>                      # Fase 3
```

Para repetir a refatoração a partir do código original, restaure o projeto antes (`git restore --source=6d1ce62 --worktree -- <projeto> ":(exclude)<projeto>/.claude"`, onde `6d1ce62` é o commit inicial).

### Validar a refatoração

Suba cada projeto refatorado:

```bash
# Projeto 1 — porta 5000
cd code-smells-project && pip install -r requirements.txt && python app.py

# Projeto 2 — porta 3000 (use PORT=3001 se a 3000 estiver ocupada)
cd ecommerce-api-legacy && npm install && npm start

# Projeto 3 — porta 5000
cd task-manager-api && pip install -r requirements.txt && python seed.py && python app.py
```

#### Credenciais de teste (somente desenvolvimento)

| Projeto | `ADMIN_SEED_PASSWORD` | `USER_SEED_PASSWORD` | Admin | Usuário comum | Login | Token na resposta |
|---|---|---|---|---|---|---|
| 1 | `admin123` | `123456` | `admin@loja.com` | `joao@email.com` | `POST /login` com `email` e `senha` | `dados.token` |
| 2 | `admin123` | `123` | `admin@fullcycle.com.br` | `leonan@fullcycle.com.br` | `POST /api/login` com `eml` e `pwd` | `token` |
| 3 | `1234` | `abcd` | `joao@email.com` | `maria@email.com` | `POST /login` com `email` e `password` | `token` |

Exemplo no PowerShell (no bash, use `export`):

```powershell
$env:ADMIN_SEED_PASSWORD = "admin123"; $env:USER_SEED_PASSWORD = "123456"; python app.py
```

O token vai no cabeçalho `Authorization: Bearer <token>`. O nível de acesso de cada rota está no README de cada projeto.

```bash
curl -i http://localhost:5000/relatorios/vendas        # projeto 1 sem token → 401
curl -s -X POST http://localhost:5000/login -H "Content-Type: application/json" \
  -d '{"email":"admin@loja.com","senha":"admin123"}'   # devolve o token
curl -i http://localhost:5000/relatorios/vendas -H "Authorization: Bearer <token>"   # → 200
curl -i -X POST http://localhost:5000/admin/query      # → 404 (removido)
curl -i http://localhost:3000/api/admin/financial-report   # projeto 2 sem token → 401
curl -i http://localhost:5000/reports/summary          # projeto 3 sem token → 401
```

A validação está correta quando os endpoints preservados respondem como antes (as exceções estão em "Mudanças de contrato") e a aplicação sobe sem erros. A própria skill faz essa comparação e imprime o resultado na seção `Validation` da saída da Fase 3.
