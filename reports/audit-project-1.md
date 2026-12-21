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
Description: SECRET_KEY fixa no código-fonte ("minha-chave-super-secreta-123"), usada pelo Flask para assinar sessão/cookies.
Impact: Qualquer pessoa com acesso ao repositório (ou ao response de /health, ver AP-05) consegue forjar sessões assinadas pela aplicação.
Recommendation: Mover a chave para variável de ambiente, lida por um módulo de configuração por ambiente (PB-01).

### [CRITICAL] SQL Injection (AP-02)
File: models.py:28, 48-50, 58-61, 68, 92, 109-111, 126-129, 140, 148-151, 155, 158-161, 163-166, 174, 188, 192, 220, 224, 279-281, 289-297
Description: Praticamente toda query do model é montada por concatenação de string com dado da requisição (id, nome, email, senha, termo de busca, filtros de preço); exemplo em login_usuario (109-111): "...WHERE email = '" + email + "' AND senha = '" + senha + "'".
Impact: Um email "' OR '1'='1' --" autentica sem senha correta; qualquer campo de texto (nome, termo de busca, categoria, filtros) permite ler, alterar ou apagar qualquer tabela do banco.
Recommendation: Trocar toda concatenação por queries parametrizadas com "?" (PB-02) em todas as funções de models.py.

### [CRITICAL] God Class / God File (AP-03)
File: models.py:1-315
Description: Um único módulo concentra CRUD de produtos, CRUD e autenticação de usuários, criação de pedidos com baixa de estoque e relatório financeiro — 315 linhas, todas com SQL cru, sem separação por domínio.
Impact: Qualquer mudança em uma entidade arrisca quebrar outra; impossível testar isoladamente; revisão de código inviável no tamanho atual.
Recommendation: Dividir em um model por domínio (produtos, usuarios, pedidos, relatorios), conforme mvc-guidelines (PB-03).

### [CRITICAL] Armazenamento inseguro de senha (AP-04)
File: database.py:75-79 (seed com senhas em claro "admin123", "123456", "senha123"), models.py:109-111 (login compara senha em texto puro), models.py:126-129 (criar_usuario grava senha sem hash)
Description: Senha é gravada e comparada em texto puro, sem hash nem salt, inclusive nos dados de seed.
Impact: Vazamento do banco (ou do endpoint /admin/query, AP-06) expõe a senha real de todos os usuários, provavelmente reutilizada em outros serviços.
Recommendation: Hash com werkzeug.security.generate_password_hash/check_password_hash no cadastro e no login (PB-04).

### [CRITICAL] Exposição de dados sensíveis (AP-05)
File: controllers.py:285-289 (health_check devolve secret_key, debug=True e db_path), models.py:79-87, 95-103 (campo senha incluído no retorno de get_todos_usuarios/get_usuario_por_id), controllers.py:132, 140 (listar_usuarios/buscar_usuario repassam esse dado ao cliente sem filtrar)
Description: O endpoint público /health devolve a SECRET_KEY e o caminho do banco; os endpoints de usuário devolvem a senha junto dos demais campos.
Impact: Qualquer chamada anônima a /health ou /usuarios vaza a chave de sessão e a senha de todos os usuários.
Recommendation: Remover segredos da resposta de /health e excluir o campo senha da serialização de usuário (PB-05).

### [CRITICAL] Endpoint perigoso sem autenticação (AP-06)
File: app.py:47-57 (/admin/reset-db apaga todas as tabelas), app.py:59-78 (/admin/query executa SQL arbitrário vindo do corpo da requisição)
Description: As duas rotas administrativas não exigem autenticação/autorização; /admin/query executa literalmente o SQL recebido no JSON.
Impact: Qualquer requisição anônima apaga a base inteira ou executa comandos arbitrários (DROP TABLE, leitura de qualquer dado) no banco.
Recommendation: Remover o endpoint de SQL arbitrário e proteger operações administrativas com autenticação e papel de admin (PB-14).

### [HIGH] Regra de negócio no controller / Fat Controller (AP-07)
File: controllers.py:24-62 (criar_produto), 64-96 (atualizar_produto), 188-220 (criar_pedido), 237-255 (atualizar_status_pedido)
Description: Os handlers fazem validação de domínio (faixa de preço, tamanho de nome, categorias válidas), decidem notificações por efeito colateral de status e orquestram a criação do pedido diretamente no controller.
Impact: Regra de negócio não é reutilizável nem testável isoladamente da camada HTTP; qualquer novo canal (CLI, fila) duplicaria a lógica.
Recommendation: Extrair validação e orquestração para uma camada de serviço/model; controller só traduz HTTP (PB-06).

### [HIGH] Estado global mutável / conexão global compartilhada (AP-08)
File: database.py:4, 7-10
Description: db_connection é uma variável de módulo alterada via global, criada uma vez e reutilizada por todas as requisições concorrentes (check_same_thread=False).
Impact: Sem isolamento entre requisições concorrentes; erro em uma transação pode deixar a conexão em estado inconsistente para as demais.
Recommendation: Conexão por requisição (ou pool), sem estado global de módulo (PB-07).

### [HIGH] Acoplamento sem injeção de dependência (AP-09)
File: models.py:5, 25, 44, 55, 66, 73, 90, 106, 123, 134, 172, 204, 236, 276, 286
Description: Toda função de acesso a dado busca a conexão global diretamente via get_db(), sem receber a dependência por injeção.
Impact: Impossível substituir o banco por um dublê em teste unitário; qualquer teste de model bate no SQLite real.
Recommendation: Receber a conexão/sessão por injeção a partir do composition root (PB-07).

### [HIGH] Configuração insegura de runtime (AP-10)
File: app.py:8, 88
Description: DEBUG fixo em True e app.run com debug=True em host 0.0.0.0.
Impact: O debugger interativo do Werkzeug fica acessível pela rede e permite execução remota de código ao acionar qualquer exceção.
Recommendation: Ler debug/host/porta de variável de ambiente, desligado por padrão (PB-01).

### [HIGH] Escrita em várias etapas sem transação / dados órfãos (AP-11)
File: models.py:133-169 (criar_pedido: checagem de estoque, insert do pedido e inserts/updates dos itens em comandos separados, sem BEGIN/ROLLBACK explícito), models.py:65-70 (deletar_produto não trata itens_pedido que referenciam o produto)
Description: A baixa de estoque e a criação dos itens do pedido são feitas em múltiplos comandos; se um falhar no meio, o pedido fica incompleto. deletar_produto apaga o produto mesmo já vendido em pedidos existentes.
Impact: Pedido pode ficar com itens inconsistentes com o estoque; produto apagado deixa itens_pedido com produto_id órfão, quebrando relatórios e histórico.
Recommendation: Envolver a escrita em uma transação única com rollback em caso de erro, e impedir/tratar a exclusão de produto referenciado (PB-10).

### [MEDIUM] Queries N+1 (AP-12)
File: models.py:171-201 (get_pedidos_usuario), 203-233 (get_todos_pedidos)
Description: Para cada pedido, uma query busca os itens; para cada item, outra query busca o nome do produto — tudo em loops aninhados.
Impact: Uma listagem com 100 pedidos de 3 itens cada dispara mais de 300 queries extras; tempo de resposta cresce linearmente com o volume de dados.
Recommendation: Buscar itens e nomes de produto com um único JOIN por listagem (PB-09).

### [MEDIUM] Lógica duplicada (AP-13)
File: models.py:9-21, 32-40, 304-313 (mapeamento linha→dicionário de produto repetido 3x); models.py:171-201 vs 203-233 (função quase idêntica para buscar itens de pedido); controllers.py:36-54 vs 81-90 (validação de criar_produto parcialmente copiada e incompleta em atualizar_produto)
Description: O mesmo bloco de conversão de linha do SQLite para dict aparece em três funções de produto; get_pedidos_usuario e get_todos_pedidos repetem a mesma lógica de buscar itens; a validação de produto foi copiada de criar para atualizar, mas incompleta.
Impact: Correção ou mudança de campo precisa ser replicada manualmente em vários lugares; já diverge (atualizar_produto não valida tamanho de nome/categoria, ver AP-14).
Recommendation: Extrair uma função única de serialização e uma única função de validação reaproveitada por criar/atualizar (PB-06).

### [MEDIUM] Validação de entrada ausente/inconsistente (AP-14)
File: controllers.py:81-92 (atualizar_produto não valida tamanho de nome nem categoria, ao contrário de criar_produto), 146-165 (criar_usuario não valida formato de email nem força de senha), 118-121 (buscar_produtos converte preco_min/preco_max com float() sem tratar valor inválido)
Description: Validações existem na criação e são esquecidas na atualização; outras nunca existiram.
Impact: Produto pode ser atualizado com nome de 1 caractere ou categoria inválida; usuário pode ser criado com "email" qualquer; filtro de busca mal formado vira erro 500 genérico em vez de 400 claro.
Recommendation: Centralizar as regras de validação em uma função única usada por ambos os fluxos (PB-12).

### [MEDIUM] Tratamento de erro não centralizado / erro engolido (AP-15)
File: controllers.py — try/except Exception repetido nas 16 funções do arquivo devolvendo str(e) ao cliente (ex.: 10-12, 21-22, 60-62, 95-96, 125-126, 164-165, 185-186, 218-220, 261-262, 291-292); app.py não define nenhum @app.errorhandler
Description: Cada handler decide sozinho o formato do erro e devolve a mensagem crua da exceção ao cliente.
Impact: Mensagens internas do banco (nomes de coluna, tipo de erro do SQLite) vazam para o cliente; qualquer ajuste no formato de erro exige editar 16 funções.
Recommendation: Handler de erro central (@app.errorhandler) e remoção do try/except redundante de cada controller (PB-08).

### [MEDIUM] Middleware inadequado — CORS aberto (AP-18)
File: app.py:9
Description: CORS(app) é chamado sem restrição de origem, liberando qualquer domínio a chamar a API.
Impact: Um site malicioso em outra origem pode fazer requisições autenticadas (cookie/sessão) contra esta API a partir do navegador da vítima.
Recommendation: Restringir origins explicitamente por ambiente (PB-08).

### [LOW] Magic numbers / literais soltos (AP-19)
File: controllers.py:43-50 (limites de preço/estoque/nome), 52 (lista de categorias inline), 242 (lista de status inline); models.py:256-262 (faixas de desconto 10000/0.1, 5000/0.05, 1000/0.02)
Description: Limites de negócio e listas de valores válidos estão espalhados como literais dentro das funções.
Impact: Mudar uma regra (nova categoria, novo patamar de desconto) exige caçar o número certo no meio do código, sem um único lugar de verdade.
Recommendation: Extrair para constantes nomeadas (PB-12).

### [LOW] Nomes ruins — parâmetro `id` sombreando builtin (AP-20)
File: controllers.py:14, 64, 98; models.py:24, 54, 65, 89
Description: Diversas funções usam id como nome de parâmetro, sombreando a função builtin id() do Python.
Impact: Reduz legibilidade e pode confundir debugging quando id() builtin é necessário no mesmo escopo.
Recommendation: Renomear para produto_id/usuario_id (PB-12).

### [LOW] print como log (AP-21)
File: controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250; app.py:56, 83-86
Description: Eventos e erros são registrados com print, incluindo mensagens que simulam envio de email/SMS/push sem nenhuma integração real.
Impact: Sem nível de log, sem destino configurável, sem correlação entre requisições; impossível filtrar ou desligar em produção.
Recommendation: Logging estruturado via biblioteca logging (PB-05).

### [LOW] Código morto — imports não usados (AP-22)
File: database.py:2 (import os nunca usado); models.py:2 (import sqlite3 nunca usado diretamente — acesso é sempre via get_db())
Description: Dois imports são declarados e nunca referenciados no corpo do arquivo.
Impact: Nenhum impacto funcional, mas sinaliza falta de limpeza e confunde quem lê o módulo achando que sqlite3 é manipulado diretamente ali.
Recommendation: Remover os imports não usados (PB-12).

## Deprecated APIs
Nenhum uso de API deprecated encontrado para Python (versão não fixada no manifesto) + Flask 3.1.1.

================================
Total: 20 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
