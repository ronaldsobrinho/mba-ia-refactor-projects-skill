================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express ^4.18.2
Files:   3 analyzed | ~180 lines of code

## Summary
CRITICAL: 5 | HIGH: 5 | MEDIUM: 4 | LOW: 4

## Findings

### [CRITICAL] Credenciais / segredos hardcoded (AP-01)
File: src/utils.js:2-5
Description: O objeto `config` grava em texto puro usuário/senha de banco (`dbPass: "senha_super_secreta_prod_123"`), a chave de gateway de pagamento (`paymentGatewayKey: "pk_live_1234567890abcdef"`, prefixo de chave live real) e o usuário de SMTP, todos como literais no código-fonte.
Impact: Qualquer pessoa com acesso ao repositório (ou a um dump/erro que vaze o módulo) tem credenciais de produção e pode processar pagamentos reais ou acessar o banco/SMTP.
Recommendation: Externalizar todos os segredos para variáveis de ambiente lidas em runtime, com `.env.example` apenas com os nomes (PB-01).

### [CRITICAL] God Class / God File (AppManager) (AP-03)
File: src/AppManager.js:1-141
Description: A classe `AppManager` concentra conexão com o banco (7), definição de schema e seed (10-23), roteamento HTTP (25-138), regra de negócio de aprovação de pagamento (46), matrícula (50), persistência de pagamento (54) e auditoria (57) — seis responsabilidades num único arquivo de 141 linhas.
Impact: Qualquer mudança (ex.: trocar o banco, adicionar um gateway de pagamento) exige editar a mesma classe gigante; impossível testar regra de negócio isoladamente da camada HTTP/banco.
Recommendation: Separar em camadas (config, models, routes, controllers, services) conforme `mvc-guidelines.md` (PB-03).

### [CRITICAL] Armazenamento inseguro de senha (AP-04)
File: src/utils.js:17-23; src/AppManager.js:18, 68
Description: `badCrypto` (utils.js:17-23) não é um hash criptográfico — é base64 repetido 10.000 vezes e cortado para 10 caracteres, sem salt, reversível em base64. É usado em `AppManager.js:68` com senha padrão `"123456"` quando o campo `pwd` não é enviado. O seed (`AppManager.js:18`) grava a senha `'123'` em texto puro direto no INSERT.
Impact: Senhas de usuários ficam efetivamente em texto reversível; usuários sem senha enviada recebem uma senha padrão previsível e compartilhada.
Recommendation: Substituir por hash forte com salt (bcrypt/argon2/scrypt) e exigir senha no cadastro, sem default (PB-04).

### [CRITICAL] Exposição de dados sensíveis em log (AP-05)
File: src/AppManager.js:45
Description: `console.log(\`Processando cartão ${cc} na chave ${config.paymentGatewayKey}\`)` grava o número completo do cartão de crédito recebido no corpo da requisição e a chave do gateway de pagamento no log da aplicação.
Impact: Qualquer pessoa com acesso aos logs (arquivo, console, agregador) obtém dados de cartão e a chave de pagamento — violação direta de PCI e vazamento de segredo.
Recommendation: Remover o log ou mascarar o cartão (últimos 4 dígitos) e nunca logar segredos de config (PB-05).

### [CRITICAL] Endpoint perigoso sem autenticação (AP-06)
File: src/AppManager.js:80, 131
Description: `GET /api/admin/financial-report` (80) expõe receita e lista de alunos por curso, e `DELETE /api/users/:id` (131) apaga um usuário — nenhum dos dois verifica identidade, papel ou token antes de executar.
Impact: Qualquer cliente anônimo pode ler o relatório financeiro completo da empresa ou apagar qualquer usuário pelo id, sem nenhuma barreira.
Recommendation: Adicionar middleware de autenticação/autorização (ex.: checagem de papel admin) antes dessas rotas (PB-14).

### [HIGH] Regra de negócio no controller/rota (Fat Controller) (AP-07)
File: src/AppManager.js:28-78, 80-129
Description: O handler de `/api/checkout` (28-78, 51 linhas) decide aprovação de pagamento por prefixo do cartão (46), cria usuário, grava matrícula, pagamento e auditoria. O handler de `/api/admin/financial-report` (80-129, 50 linhas) monta e agrega manualmente o relatório financeiro (somatório de receita, lista de alunos) dentro da própria rota.
Impact: Regra de negócio e formatação de resposta ficam acopladas ao transporte HTTP; não dá para testar "aprovar pagamento" ou "montar relatório" sem simular uma requisição Express inteira.
Recommendation: Extrair a lógica para controllers/services, deixando a rota apenas orquestrar request → service → response (PB-06).

### [HIGH] Estado global mutável (AP-08)
File: src/utils.js:9-10, 14, 25
Description: `globalCache` (9) é um objeto de módulo mutado por `logAndCache` (14) e `totalRevenue` (10) é uma variável de módulo exportada (25), ambos sem dono nem ciclo de vida — compartilhados por todas as requisições simultâneas.
Impact: Dados de uma requisição podem vazar/colidir com os de outra sob concorrência; não há como isolar ou limpar esse estado entre testes.
Recommendation: Eliminar o cache global ou movê-lo para um serviço com escopo controlado e injetado (PB-07).

### [HIGH] Acoplamento sem injeção de dependência (AP-09)
File: src/AppManager.js:7
Description: O construtor de `AppManager` cria diretamente `new sqlite3.Database(':memory:')` — a classe de domínio instancia sua própria conexão de banco em vez de recebê-la pronta.
Impact: Impossível substituir o banco por um mock/fake em teste unitário, ou trocar de SQLite para outro banco sem editar a classe.
Recommendation: Injetar a conexão/repositório via construtor ou módulo de config central (PB-07).

### [HIGH] Configuração insegura de runtime (AP-10)
File: src/utils.js:1-7
Description: Porta (`port: 3000`) e todos os demais parâmetros de config são literais fixos no código-fonte; não há leitura de `process.env` em nenhum ponto do projeto, nem distinção entre ambientes (dev/prod).
Impact: Não dá para rodar a mesma aplicação em outro ambiente/porta sem editar e republicar o código; segredos de produção ficam versionados junto do código.
Recommendation: Ler porta e config via variáveis de ambiente com valor padrão, carregadas num módulo `config/` central (PB-01).

### [HIGH] Escrita em várias etapas sem transação / dados órfãos (AP-11)
File: src/AppManager.js:50-57, 131-137
Description: O checkout grava matrícula (50), pagamento (54) e auditoria (57) em três `INSERT` sequenciais sem transação — se um falhar depois do anterior ter sido confirmado, fica órfão. `DELETE /api/users/:id` (131-137) apaga o usuário sem tratar as matrículas/pagamentos relacionados — o próprio comentário do código admite: "matrículas e pagamentos ficaram sujos no banco" (135).
Impact: Falha parcial deixa matrícula sem pagamento (ou vice-versa) e usuários deletados deixam registros órfãos referenciando um `user_id`/`enrollment_id` inexistente, corrompendo relatórios futuros.
Recommendation: Envolver as escritas relacionadas em uma transação e, na exclusão, tratar os registros dependentes explicitamente (PB-10).

### [MEDIUM] Queries N+1 (AP-12)
File: src/AppManager.js:83-127
Description: Para montar o relatório, o código busca todos os cursos (83), depois para cada curso busca as matrículas (92) e, para cada matrícula, faz mais duas queries aninhadas (usuário em 104, pagamento em 106) — N consultas dentro de loops sobre resultados de outras consultas.
Impact: Com C cursos e E matrículas, o endpoint dispara até `1 + C + C*E*2` queries; o tempo de resposta cresce proporcionalmente aos dados, podendo travar com poucas centenas de registros.
Recommendation: Substituir por um JOIN único (ou poucas queries agregadas por `GROUP BY`) que traga curso, matrícula, aluno e pagamento de uma vez (PB-09).

### [MEDIUM] Validação de entrada ausente (AP-14)
File: src/AppManager.js:35, 131-133
Description: O checkout (35) só verifica presença de `usr`, `eml`, `c_id`, `card` — não valida formato de e-mail, tipo/faixa de `c_id`, formato do cartão, nem exige senha. `DELETE /api/users/:id` (131-133) usa `req.params.id` direto na query sem checar se é um número válido.
Impact: Requisições com `c_id` não numérico, e-mail inválido ou `id` arbitrário chegam ao banco sem erro claro, produzindo respostas inconsistentes (ex.: "curso não encontrado" para um id malformado) em vez de um 400 informativo.
Recommendation: Validar tipo, presença e formato de todos os campos de entrada antes de tocar o banco, numa camada única de validação (PB-12).

### [MEDIUM] Tratamento de erro não centralizado / erro engolido (AP-15)
File: src/AppManager.js:38, 41, 51, 55, 84, 133-136; src/app.js (ausente)
Description: Cada callback de banco repete seu próprio `if (err) return res.status(500).send(...)` (38, 41, 51, 55, 84) com mensagens diferentes para o mesmo tipo de falha. Em `DELETE /api/users/:id` (133-136) o parâmetro `err` do callback nem é verificado — a rota sempre responde sucesso mesmo se o `DELETE` falhar. Não existe middleware de erro (`(err, req, res, next)`) registrado em `src/app.js`.
Impact: Erros de banco na exclusão de usuário são completamente engolidos (cliente recebe 200 mesmo com falha real), e o formato de erro varia rota a rota, dificultando tratamento uniforme no cliente.
Recommendation: Centralizar o tratamento de erro num middleware Express único e sempre checar `err` nos callbacks (PB-08).

### [MEDIUM] Callback hell / agregação assíncrona manual (AP-17)
File: src/AppManager.js:37-77, 83-127
Description: O checkout aninha 5 níveis de callback (courses → users → enroll → payment → audit, 37-77). O relatório financeiro usa contadores manuais (`coursesPending`, `enrPending`) decrementados em callbacks de 4 níveis de profundidade (86, 93, 97, 117-121) só para saber quando todas as queries assíncronas terminaram.
Impact: Código difícil de seguir e de testar; qualquer schema novo de callback (erro não tratado, ordem de execução) pode travar a resposta (ex.: `res.json` nunca chamado) ou duplicar envio de resposta.
Recommendation: Converter para `async/await` com um wrapper Promise sobre o driver sqlite3 (ou trocar para um driver com suporte nativo a Promise) (PB-13).

### [LOW] Magic numbers / literais soltos (AP-19)
File: src/utils.js:19; src/AppManager.js:46, 68
Description: O loop de "hash" usa o literal `10000` sem nome (utils.js:19); a aprovação de pagamento decide por `cc.startsWith("4")` (46); a senha padrão `"123456"` está embutida direto na chamada (68).
Impact: Regras de negócio (ex.: "cartão começando com 4 é aprovado") ficam escondidas em literais, sem nome que explique a intenção, e mudar o valor exige caçar o literal no meio do código.
Recommendation: Extrair para constantes nomeadas num módulo `constants` (PB-12).

### [LOW] Nomes ruins (AP-20)
File: src/AppManager.js:29-33; src/utils.js:17
Description: Variáveis de uma letra fora de laços curtos (`u`, `e`, `p`, `cid`, `cc`, 29-33) escondem o que cada campo representa; a função `badCrypto` (utils.js:17) admite no próprio nome que não é um hash seguro, mas segue em uso de produção; mensagens de erro/log misturam português e inglês sem critério (`"Erro DB"`, `console.log`, `"Bad Request"`).
Impact: Aumenta o tempo de leitura e o risco de erro ao alterar o checkout, já que não há como saber pelo nome da variável o que cada campo do corpo representa.
Recommendation: Renomear para nomes descritivos (`username`, `email`, `password`, `courseId`, `cardNumber`) e padronizar o idioma das mensagens (PB-12).

### [LOW] console.log como log (AP-21)
File: src/utils.js:13
Description: `logAndCache` usa `console.log(\`[LOG] Salvando no cache: ${key}\`)` como único mecanismo de log, sem nível (info/warn/error) nem estrutura.
Impact: Não dá para filtrar, desativar em produção ou direcionar esse log para um coletor sem reescrever a chamada.
Recommendation: Usar um logger estruturado com níveis configuráveis (PB-05).

### [LOW] Código morto (AP-22)
File: src/utils.js:10, 25; src/AppManager.js:2
Description: `totalRevenue` é declarado (utils.js:10), exportado (25) e importado em `AppManager.js:2`, mas nunca é lido ou incrementado em lugar nenhum do projeto.
Impact: Nenhum — mas sinaliza uma funcionalidade (acumular receita total) que foi abandonada pela metade e pode confundir quem lê o código achando que está em uso.
Recommendation: Remover a variável e a exportação não utilizadas (PB-12).

## Deprecated APIs
Nenhum uso de API deprecated encontrado para Node.js + Express ^4.18.2 (verificado: sem `req.param()`, `res.send(status)`, `app.del()`, `bodyParser()`, `new Buffer()`, `url.parse()`, `fs.exists()`, `crypto.createCipher()` ou `util.isArray()` no código).

================================
Total: 18 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
