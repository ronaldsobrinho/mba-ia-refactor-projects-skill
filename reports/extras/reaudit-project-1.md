================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   41 analyzed | ~1044 lines of code

## Summary
CRITICAL: 0 | HIGH: 0 | MEDIUM: 1 | LOW: 1

## Findings

### [MEDIUM] Validação de entrada ausente (AP-14)
File: src/controllers/pedido_controller.py:17, 50; src/controllers/produto_controller.py:26, 35; src/controllers/usuario_controller.py:22, 31
Description: Os corpos são lidos com request.get_json(silent=True), que só converte ValueError em None. Um JSON com aninhamento extremo (ex.: 100.000 caracteres "[") faz o parser lançar RecursionError, que não é ValueError. A exceção passa pelos validadores e cai no handler genérico de src/middlewares/error_handler.py:22-27.
Impact: Entrada inválida responde 500 em vez de 400, inclusive nas rotas públicas POST /login e POST /usuarios, e cada chamada grava um stack trace no log. Não vaza dados nem derruba a aplicação.
Recommendation: Tratar o caso em um único ponto, respondendo 400 (ex.: errorhandler de RecursionError em error_handler.py, ao lado do de OverflowError) e manter a validação nos validadores existentes (PB-12).

### [LOW] Nomes ruins (AP-20)
File: src/controllers/produto_controller.py:51, src/views/produto_routes.py:9
Description: A função buscar_todos atende GET /produtos/busca e faz busca filtrada por termo, categoria e preço. Quem devolve todos os produtos é listar.
Impact: O nome induz a erro na leitura e na manutenção, ainda mais ao lado de buscar, que obtém um produto por id.
Recommendation: Renomear para pesquisar e atualizar a referência na rota (PB-12). O caminho HTTP não muda.

## Deprecated APIs
- Nenhum uso de API deprecated encontrado para Python e Flask 3.1.1, flask-cors 5.0.1, itsdangerous 2.2.0.

================================
Total: 2 findings
================================
