================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express ^4.18.2
Files:   3 analyzed | ~180 lines of code

## Summary
CRITICAL: 5 | HIGH: 4 | MEDIUM: 5 | LOW: 4

## Findings

### [CRITICAL] Credenciais / segredos hardcoded (AP-01)
File: src/utils.js:1-7
Description: O objeto `config` grava em texto puro `dbPass` ("senha_super_secreta_prod_123"), `paymentGatewayKey` ("pk_live_1234567890abcdef", prefixo de chave real de gateway de pagamento) e `smtpUser`, sem vir de variável de ambiente.
Impact: Qualquer pessoa com acesso ao repositório lê a chave de produção do gateway de pagamento e a senha do banco; vazamento do código-fonte compromete sistemas externos.
Recommendation: Extrair todo o objeto `config` para variáveis de ambiente, sem valor padrão para segredos (PB-01).

### [CRITICAL] God Class / God File (AP-03)
File: src/AppManager.js:4-141
Description: A classe `AppManager` reúne conexão/schema do banco (7, 10-23), seed de dados (18-21), definição de rotas (25-138), regra de negócio de checkout e aprovação de pagamento (43-64), agregação de relatório financeiro (80-129) e resposta HTTP — seis responsabilidades num único arquivo de 141 linhas.
Impact: Qualquer mudança (ex.: trocar o banco, mudar a regra de pagamento) arrisca quebrar rotas não relacionadas; impossível testar a regra de negócio sem subir um servidor Express inteiro.
Recommendation: Quebrar em camadas — config, models (`CourseModel`, `UserModel`, `EnrollmentModel`, `PaymentModel`), services (`CheckoutService`, `ReportService`), controllers e routes, com `app.js` como composition root (PB-03).

### [CRITICAL] Armazenamento inseguro de senha (AP-04)
File: src/utils.js:17-23, src/AppManager.js:18, src/AppManager.js:68
Description: `badCrypto` (utils.js:17-23) não é um hash criptográfico — é um loop de 10.000 repetições sobre o base64 da própria senha, reversível e sem salt. O seed grava a senha `'123'` em claro (AppManager.js:18) e, se a senha vier vazia na criação de usuário durante o checkout, o código aplica a senha padrão `"123456"` (AppManager.js:68).
Impact: Qualquer um que leia o "hash" recupera a senha original fazendo o base64 reverso; contas sem senha informada ficam protegidas por uma senha padrão conhecida publicamente no código.
Recommendation: Trocar `badCrypto` por hash forte com salt (`crypto.scryptSync` ou equivalente) e eliminar todo valor padrão de senha — senha ausente na criação responde 400 (PB-04).

### [CRITICAL] Exposição de dados sensíveis em log (AP-05)
File: src/AppManager.js:45
Description: `console.log(\`Processando cartão ${cc} na chave ${config.paymentGatewayKey}\`)` grava o número completo do cartão de crédito e a chave do gateway de pagamento em texto puro no log a cada checkout.
Impact: Qualquer pessoa com acesso aos logs (arquivo, console, agregador) obtém o número completo do cartão do cliente e a chave de produção do gateway.
Recommendation: Remover o log do cartão e da chave; logar no máximo os últimos 4 dígitos do cartão, sem nenhum segredo de configuração (PB-05).

### [CRITICAL] Endpoint perigoso sem autenticação (AP-06)
File: src/AppManager.js:80, src/AppManager.js:131
Description: `GET /api/admin/financial-report` expõe o relatório financeiro completo (receita e lista de alunos por curso) e `DELETE /api/users/:id` apaga um usuário — nenhuma das duas rotas verifica identidade ou papel de quem chama.
Impact: Qualquer pessoa na internet lê o faturamento da plataforma e apaga qualquer usuário sem autenticação.
Recommendation: Proteger as duas rotas com middleware de autenticação + papel de admin lido do banco a partir do token, nunca do corpo da requisição (PB-14).

### [HIGH] Regra de negócio no controller/rota — Fat Controller (AP-07)
File: src/AppManager.js:28-78, src/AppManager.js:80-129
Description: O handler de `POST /api/checkout` (50 linhas) decide se o pagamento é aprovado pelo prefixo do cartão (`cc.startsWith("4")`, linha 46), cria usuário, gera hash de senha, grava matrícula, pagamento e auditoria — tudo dentro da rota. O handler de `GET /api/admin/financial-report` (49 linhas) faz a agregação de receita e lista de alunos também dentro da rota.
Impact: A regra de aprovação de pagamento e o cálculo de receita não podem ser testados nem reaproveitados sem simular uma requisição HTTP completa; qualquer ajuste de regra exige mexer no roteamento.
Recommendation: Mover a decisão de pagamento e a montagem do relatório para services (`CheckoutService`, `ReportService`) chamados por controllers finos (PB-06).

### [HIGH] Estado global mutável (AP-08)
File: src/utils.js:9-10, src/utils.js:25, src/AppManager.js:2
Description: `globalCache` (utils.js:9) e `totalRevenue` (utils.js:10) são variáveis de módulo exportadas e mutáveis, sem dono nem ciclo de vida — `logAndCache` (chamada em AppManager.js:59) escreve em `globalCache` a cada checkout.
Impact: Estado compartilhado entre todas as requisições concorrentes sem isolamento, dificultando testes e causando comportamento imprevisível sob carga.
Recommendation: Substituir por instância injetada (cache por serviço) com dono e ciclo de vida definidos, sem export de estado mutável (PB-07).

### [HIGH] Acoplamento sem injeção de dependência (AP-09)
File: src/AppManager.js:4-8
Description: O construtor de `AppManager` cria a própria conexão (`new sqlite3.Database(':memory:')`, linha 7) e a guarda em `this.db`, usada diretamente por todos os handlers — não há como substituir o banco por um dublê em teste.
Impact: Testar qualquer rota exige o SQLite real em memória; impossível isolar a regra de negócio da camada de dados.
Recommendation: Injetar a conexão (ou os models) no construtor, criada uma vez no composition root (`app.js`) e passada para quem precisa (PB-07).

### [HIGH] Escrita em várias etapas sem transação / dados órfãos (AP-11)
File: src/AppManager.js:50, src/AppManager.js:54, src/AppManager.js:57, src/AppManager.js:131-137
Description: O checkout insere matrícula (50), pagamento (54) e log de auditoria (57) em três `INSERT` separados sem `BEGIN/COMMIT/ROLLBACK`; se o segundo ou terceiro falhar, a matrícula já gravada fica órfã. `DELETE /api/users/:id` (131-137) apaga o usuário sem tratar matrículas e pagamentos relacionados — o próprio texto da resposta admite isso ("as matrículas e pagamentos ficaram sujos no banco").
Impact: Falha parcial deixa matrícula sem pagamento associado ou paga sem o log de auditoria; exclusão de usuário deixa registros órfãos em `enrollments` e `payments`, corrompendo relatórios futuros.
Recommendation: Envolver as escritas do checkout em uma transação única e, na exclusão de usuário, tratar (apagar ou arquivar) matrículas e pagamentos relacionados na mesma transação (PB-10).

### [MEDIUM] Queries N+1 (AP-12)
File: src/AppManager.js:92, src/AppManager.js:104, src/AppManager.js:106
Description: Para montar o relatório financeiro, o código consulta `enrollments` dentro do `forEach` de cursos (92) e, para cada matrícula, consulta `users` (104) e `payments` (106) separadamente — N+1 aninhado duas vezes.
Impact: Com C cursos e E matrículas por curso, o relatório dispara até `C + C*E*2` consultas ao banco, degradando conforme a base cresce.
Recommendation: Substituir pelas três consultas aninhadas por uma única query com `LEFT JOIN` entre `courses`, `enrollments`, `users` e `payments` (PB-09).

### [MEDIUM] Lógica duplicada (AP-13)
File: src/AppManager.js:41, src/AppManager.js:84
Description: O tratamento de erro de banco `if (err) return res.status(500).send("Erro DB")` é repetido literalmente em dois handlers diferentes, sem função ou middleware compartilhado.
Impact: Mudar o formato de erro (ex.: para JSON padronizado) exige editar cada ocorrência manualmente, e é fácil esquecer uma.
Recommendation: Centralizar em um middleware de erro único que todos os handlers acionam via `next(err)` (PB-08, mesma correção do AP-15 abaixo).

### [MEDIUM] Validação de entrada ausente (AP-14)
File: src/AppManager.js:131-137
Description: `DELETE /api/users/:id` usa `req.params.id` diretamente na query sem checar se é um número válido nem se o usuário existe antes de apagar.
Impact: Um `id` não numérico ou inexistente ainda retorna 200 com a mensagem de sucesso, escondendo o erro real do cliente da API.
Recommendation: Validar o formato do `id` e responder 404 quando o usuário não existir, usando o validador único do projeto (PB-12).

### [MEDIUM] Tratamento de erro não centralizado / erro engolido (AP-15)
File: src/AppManager.js:92, src/AppManager.js:104, src/AppManager.js:106, src/AppManager.js:133
Description: Os callbacks de `db.all`/`db.get` nas linhas 92, 104 e 106 recebem `err` e nunca o checam; a linha 133 (`DELETE /api/users/:id`) ignora `err` completamente. Não existe nenhum middleware de erro registrado em `src/app.js`.
Impact: Uma falha real do banco nessas chamadas passa despercebida — a resposta pode sair incompleta ou "bem-sucedida" mesmo com erro, dificultando o diagnóstico.
Recommendation: Registrar um middleware de erro central do Express (`(err, req, res, next)`) e propagar todo `err` para ele em vez de ignorá-lo (PB-08).

### [MEDIUM] Callback hell / agregação assíncrona manual (AP-17)
File: src/AppManager.js:80-129
Description: `GET /api/admin/financial-report` aninha quatro níveis de callback (cursos → matrículas → usuário → pagamento) e usa contadores manuais (`coursesPending`, `enrPending`) para saber quando chamar `res.json(report)`.
Impact: A ordem dos cursos/alunos no relatório pode variar entre execuções e o código é difícil de seguir e de testar; um erro de contagem trava a resposta (nunca chama `res.json`).
Recommendation: Trocar os callbacks por `async/await` sobre uma Promise-wrapper do `sqlite3`, substituindo a agregação manual pela query com `JOIN` do PB-09 (PB-13).

### [LOW] Magic numbers / literais soltos (AP-19)
File: src/AppManager.js:46, src/AppManager.js:68, src/utils.js:19, src/utils.js:22
Description: A aprovação de pagamento depende do literal `"4"` (prefixo do cartão, linha 46); a senha padrão é o literal `"123456"` (linha 68); `badCrypto` usa os literais `10000` (iterações) e `2`/`10` (tamanhos de substring) sem nome nem constante.
Impact: O significado de cada número só é descoberto lendo o código linha a linha; mudar a regra exige localizar o literal certo sem garantia de pegar todas as ocorrências.
Recommendation: Extrair para constantes nomeadas (PB-12).

### [LOW] Nomes ruins (AP-20)
File: src/AppManager.js:29-33, src/utils.js:17
Description: Variáveis de uma letra fora de laços curtos (`u`, `e`, `p`, `cid`, `cc`, linhas 29-33) escondem o que cada campo representa; a função `badCrypto` (utils.js:17) já declara no próprio nome que não deveria ser usada para proteger senhas.
Impact: Leitura e manutenção mais lentas; o nome `badCrypto` sinaliza um risco que foi ignorado em vez de corrigido.
Recommendation: Renomear para nomes que expressem o domínio (`userName`, `email`, `password`, `courseId`, `cardNumber`) e eliminar/renomear `badCrypto` ao trocar a implementação (PB-12).

### [LOW] `console.log` como log (AP-21)
File: src/utils.js:13, src/app.js:13
Description: `logAndCache` (utils.js:13) e a inicialização do servidor (app.js:13) usam `console.log` sem nível nem formato estruturado para registrar eventos.
Impact: Sem nível (info/warn/error) nem formato consistente, não há como filtrar ou agregar esses logs em produção.
Recommendation: Trocar por um logger com níveis (PB-05, mesma correção do AP-05 acima, aplicada aos usos não sensíveis).

### [LOW] Código morto (AP-22)
File: src/utils.js:10, src/utils.js:25, src/AppManager.js:2
Description: `totalRevenue` é declarado (utils.js:10), exportado (utils.js:25) e importado em `AppManager.js:2`, mas nunca lido nem atualizado em lugar nenhum do código.
Impact: Sugere ao leitor que existe um acumulador de receita funcionando, quando na prática não faz nada — risco de alguém assumir que esse valor é confiável.
Recommendation: Remover a variável, seu export e o import não usado (PB-12).

## Deprecated APIs
Nenhum uso de API deprecated encontrado para Node.js + Express ^4.18.2 (o projeto já usa `Buffer.from`, `express.json()`, `app.delete`, `res.status().send()`/`res.status().json()` — nenhum uso de `new Buffer()`, `url.parse()`, `bodyParser()` solto, `req.param()`, `res.send(status)`/`res.json(status, body)` ou `app.del()`).

================================
Total: 18 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
