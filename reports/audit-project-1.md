================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   4 analyzed | ~784 lines of code

## Summary
CRITICAL: 6 | HIGH: 5 | MEDIUM: 5 | LOW: 4

## Findings

### [CRITICAL] Credenciais / segredos hardcoded (AP-01)
File: app.py:7
Description: `app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"` é um literal fixo no código-fonte, versionado junto com o projeto.
Impact: Quem ler o repositório (ou o endpoint `/health`, que também devolve essa chave — ver AP-05) consegue forjar sessões/cookies assinados pela aplicação.
Recommendation: Mover a secret key para variável de ambiente lida na config (PB-01), nunca com valor padrão fixo em código versionado.

### [CRITICAL] SQL Injection (AP-02)
File: models.py:28, 47-50, 58-60, 68, 92, 109-111, 126-128, 140, 148-150, 155, 158-160, 163-165, 174, 188, 192, 220, 224, 280, 291-297
Description: Praticamente toda query do models.py é montada por concatenação de string com dado vindo da requisição, incluindo o login (`"SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"`, models.py:109-111) e a busca de produtos com `LIKE '%" + termo + "%'` (models.py:291-297).
Impact: Um email `' OR '1'='1' --` autentica sem senha; parâmetros de busca ou IDs permitem ler, alterar ou apagar qualquer tabela do banco.
Recommendation: Substituir toda concatenação por queries parametrizadas com `?` (PB-02) em todas as funções de models.py, sem exceção.

### [CRITICAL] God Class / God File (AP-03)
File: models.py:1-315, database.py:1-87
Description: models.py (315 linhas) concentra acesso a dados de 4 domínios distintos (produtos, usuários, pedidos, relatórios) e regra de negócio (verificação de estoque em models.py:144-145, cálculo de desconto em models.py:256-262); database.py reúne conexão, schema (`CREATE TABLE`) e seed de dados no mesmo módulo e função (database.py:7-86).
Impact: Qualquer mudança em um domínio arrisca quebrar outro; o arquivo não pode ser testado ou evoluído em partes isoladas.
Recommendation: Dividir models.py em um módulo por domínio (produtos, usuários, pedidos, relatórios) e mover a regra de negócio para controllers/services; separar conexão, schema e seed em módulos próprios dentro de config (PB-03).

### [CRITICAL] Armazenamento inseguro de senha (AP-04)
File: database.py:75-79, models.py:105-120, models.py:122-131
Description: Senhas de seed gravadas em texto puro (`"admin123"`, `"123456"`, `"senha123"`, database.py:76-79); `login_usuario` compara senha em texto puro na própria query SQL (models.py:109-111); `criar_usuario` grava a senha recebida sem hash (models.py:126-128).
Impact: Vazamento do banco (ou do próprio `/admin/query`, AP-06) expõe a senha real de todos os usuários, inclusive do admin.
Recommendation: Aplicar hash com salt (ex.: Werkzeug `generate_password_hash`/`check_password_hash`) na criação e no login, e nunca usar senha padrão (PB-04).

### [CRITICAL] Exposição de dados sensíveis (AP-05)
File: models.py:79-87, 95-101, controllers.py:264-290
Description: `get_todos_usuarios` e `get_usuario_por_id` devolvem o campo `"senha"` (models.py:83, 99) que chega ao cliente via `/usuarios` e `/usuarios/<id>`; `health_check` devolve `"secret_key": "minha-chave-super-secreta-123"` e `"debug": True` na resposta pública (controllers.py:288-289).
Impact: Qualquer chamada a esses endpoints (sem autenticação) vaza senha de usuários e a chave secreta da aplicação.
Recommendation: Remover `senha` da serialização de usuário e remover `secret_key`/`debug` da resposta de `/health` (PB-05).

### [CRITICAL] Endpoint perigoso sem autenticação (AP-06)
File: app.py:47-57, app.py:59-78, app.py:28 (relatorio_vendas)
Description: `/admin/reset-db` apaga todas as tabelas (app.py:51-54) e `/admin/query` executa qualquer SQL enviado no corpo da requisição (`cursor.execute(query)`, app.py:69) sem nenhuma verificação de identidade ou papel; `/relatorios/vendas` (dado financeiro) também é público.
Impact: Qualquer pessoa na rede consegue apagar o banco inteiro ou executar comandos arbitrários no SQLite (leitura, alteração ou exclusão de qualquer dado) sem se autenticar.
Recommendation: Exigir autenticação e papel admin nessas rotas (PB-14); remover por completo o endpoint que executa SQL arbitrário — não existe correção segura para ele além de eliminá-lo.

### [HIGH] Regra de negócio no controller/rota (Fat Controller) (AP-07)
File: controllers.py:24-62, 64-96, 188-220, 237-255
Description: `criar_produto`/`atualizar_produto` fazem validação de domínio completa inline (faixas, categorias válidas); `criar_pedido` dispara "notificações" (`print("ENVIANDO EMAIL...")`, controllers.py:208-210); `atualizar_status_pedido` decide ações de negócio por status (controllers.py:247-250).
Impact: Regra de negócio espalhada pelos controllers não pode ser reutilizada nem testada sem HTTP, e diverge silenciosamente entre criar/atualizar (ver AP-13).
Recommendation: Extrair validação e regras para uma camada de serviço/model, deixando o controller só orquestrar request → service → response (PB-06).

### [HIGH] Estado global mutável / conexão global compartilhada (AP-08)
File: database.py:4, 8-10
Description: `db_connection` é uma variável de módulo (`global db_connection`) criada uma vez e reutilizada por todas as requisições, com `check_same_thread=False` para contornar a limitação do SQLite.
Impact: Conexão única compartilhada entre requisições concorrentes pode causar condição de corrida e torna impossível isolar o banco em testes.
Recommendation: Substituir por conexão por requisição (ou pool/factory) sem estado global de módulo (PB-07).

### [HIGH] Acoplamento sem injeção de dependência (AP-09)
File: app.py:49, 66, controllers.py:3, 266
Description: `app.py` chama `get_db()` diretamente dentro das rotas admin, pulando controllers e models; `controllers.py` importa `database` e chama `get_db()` direto em `health_check`, pulando a camada de models.
Impact: Não há como trocar a fonte de dados em teste nem garantir que toda query passe pela mesma camada de acesso a dados.
Recommendation: Toda rota deve falar só com controllers, e todo acesso a dados só com models; remover o import de `database` fora de models (PB-07).

### [HIGH] Configuração insegura de runtime (AP-10)
File: app.py:8, 88
Description: `app.config["DEBUG"] = True` e `app.run(host="0.0.0.0", port=5000, debug=True)` fixam debug ligado e bind em todas as interfaces diretamente no código.
Impact: Com debug ligado, o Werkzeug expõe um console interativo na página de erro, permitindo execução remota de código se a aplicação travar com uma exceção.
Recommendation: Ler debug/host/porta de variáveis de ambiente, com debug desligado por padrão fora de desenvolvimento (PB-01).

### [HIGH] Escrita em várias etapas sem transação / dados órfãos (AP-11)
File: models.py:133-169, 65-70
Description: `criar_pedido` verifica estoque, insere o pedido, insere cada item e decrementa estoque em comandos separados sem `BEGIN/COMMIT/ROLLBACK` atômico; `deletar_produto` apaga o produto sem tratar os `itens_pedido` que o referenciam.
Impact: Uma falha no meio do loop deixa pedido/estoque inconsistentes; apagar um produto já vendido deixa itens de pedido órfãos apontando para um produto inexistente.
Recommendation: Envolver toda a gravação do pedido em uma transação única com rollback em caso de erro, e decidir explicitamente o que fazer com itens_pedido ao excluir um produto (bloquear exclusão ou manter histórico) (PB-10).

### [MEDIUM] Queries N+1 (AP-12)
File: models.py:171-201, 203-233, 239-254
Description: `get_pedidos_usuario` e `get_todos_pedidos` abrem um `cursor2`/`cursor3` dentro do laço de cada pedido para buscar itens e depois o nome do produto; `relatorio_vendas` faz uma `COUNT` separada por status (pendente/aprovado/cancelado) que poderia ser um único `GROUP BY`.
Impact: Com N pedidos e M itens por pedido, o número de queries cresce proporcionalmente, degradando performance conforme a tabela cresce.
Recommendation: Buscar itens com um `JOIN` ou uma query por lote fora do laço, e trocar as contagens por status por um único `GROUP BY status` (PB-09).

### [MEDIUM] Lógica duplicada (AP-13)
File: models.py:9-21, 31-40, 302-313, 171-201, 203-233; controllers.py:30-50, 74-90
Description: O mapeamento linha→dicionário de produto é repetido em três funções de models.py; `get_pedidos_usuario` e `get_todos_pedidos` repetem quase o mesmo bloco de montagem de pedido+itens; a validação de produto em `criar_produto` (controllers.py:43-50) não é repetida por completo em `atualizar_produto` (faltam os checks de tamanho de nome e categoria válida).
Impact: Mudar uma regra de validação ou formatação exige lembrar de replicar em vários lugares; já há divergência real entre criar e atualizar produto.
Recommendation: Extrair uma função única de serialização de produto/pedido e uma função única de validação usada por criar e atualizar (PB-06).

### [MEDIUM] Validação de entrada ausente (AP-14)
File: controllers.py:81-90, 195-201
Description: `atualizar_produto` não valida tamanho de nome nem categoria válida (ao contrário de `criar_produto`); `criar_pedido` usa `dados.get("usuario_id")`/`itens` sem checar o formato de cada item (`produto_id`, `quantidade` podem faltar ou vir com tipo errado antes de chegar em `models.criar_pedido`).
Impact: Atualizar um produto aceita nome de 1 caractere ou categoria inexistente; um item de pedido malformado só falha dentro do model, com erro menos claro.
Recommendation: Unificar a validação de produto (criar e atualizar) e validar a estrutura de cada item do pedido antes de chamar o model (PB-12).

### [MEDIUM] Tratamento de erro não centralizado / erro engolido (AP-15)
File: controllers.py (todas as funções, cada uma com seu próprio `try/except Exception as e: return jsonify({"erro": str(e)})`), app.py (sem `@app.errorhandler` registrado)
Description: Toda função de controllers.py repete o mesmo bloco `try/except Exception` e devolve `str(e)` cru ao cliente; não existe um handler de erro central em app.py.
Impact: Mensagens de exceção do Python/SQLite (detalhes internos) vazam para o cliente (reforça AP-05), e qualquer ajuste no formato de erro precisa ser replicado em todas as funções.
Recommendation: Registrar um `@app.errorhandler` central que trata exceções e padroniza a resposta de erro, removendo os `try/except` repetidos dos controllers (PB-08).

### [MEDIUM] Middleware inadequado (AP-18)
File: app.py:9
Description: `CORS(app)` é chamado sem nenhuma configuração de origem, liberando qualquer domínio a chamar a API.
Impact: Qualquer site de terceiros pode fazer requisições autenticadas por cookie/sessão contra essa API a partir do navegador do usuário.
Recommendation: Restringir `CORS` às origens realmente necessárias (PB-08).

## Deprecated APIs
Nenhum uso de API deprecated encontrado para Python (stack do manifesto: Flask 3.1.1, flask-cors 5.0.1). Não há uso de SQLAlchemy, `datetime.utcnow()`, `pkg_resources`, `distutils` ou `@app.before_first_request` no código do projeto.

### [LOW] Magic numbers / literais soltos (AP-19)
File: models.py:256-262, controllers.py:47-50, 52, 242
Description: Faixas de desconto (`10000`/`0.1`, `5000`/`0.05`, `1000`/`0.02`, models.py:256-262), limites de nome (`2`/`200`, controllers.py:47-50) e listas de categorias/status válidos (controllers.py:52, 242) estão soltos no meio do código.
Impact: Mudar uma regra de negócio exige caçar o literal certo no meio da função, com risco de esquecer uma ocorrência.
Recommendation: Extrair para constantes nomeadas no topo do módulo (PB-12).

### [LOW] Nomes ruins (AP-20)
File: controllers.py:14, 56, 64, 98; models.py:24, 65, 89
Description: O parâmetro/variável `id` sombra o builtin `id()` do Python em várias funções de controllers.py e models.py.
Impact: Reduz legibilidade e pode confundir quem tentar usar `id()` nessas funções.
Recommendation: Renomear para `produto_id`/`usuario_id` conforme o domínio (PB-12).

### [LOW] `print`/`console.log` como log (AP-21)
File: app.py:56, 83-86; controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 248, 250
Description: Eventos e erros são registrados com `print`, incluindo mensagens que simulam integrações externas inexistentes ("ENVIANDO EMAIL", "ENVIANDO SMS", "ENVIANDO PUSH", controllers.py:208-210).
Impact: Sem nível de log nem formato estruturado, não dá para filtrar ou desativar esses logs em produção, nem integrá-los a uma ferramenta de observabilidade.
Recommendation: Substituir por um logger configurável (módulo `logging`) e remover os prints que simulam integrações inexistentes (PB-05).

### [LOW] Código morto: imports não usados (AP-22)
File: database.py:2, models.py:2
Description: `import os` em database.py e `import sqlite3` em models.py nunca são usados nessas funções.
Impact: Nenhum impacto funcional, mas confunde quem lê o arquivo sobre dependências reais do módulo.
Recommendation: Remover os imports não utilizados (PB-12).

================================
Total: 20 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
