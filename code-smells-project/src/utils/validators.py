NOME_PRODUTO_MIN_LEN = 2
NOME_PRODUTO_MAX_LEN = 200

CATEGORIAS_VALIDAS = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]

STATUS_PEDIDO_VALIDOS = ["pendente", "aprovado", "enviado", "entregue", "cancelado"]

# (faturamento mínimo, percentual de desconto)
FAIXAS_DESCONTO = [(10000, 0.10), (5000, 0.05), (1000, 0.02)]


def calcular_desconto(faturamento):
    for minimo, percentual in FAIXAS_DESCONTO:
        if faturamento > minimo:
            return faturamento * percentual
    return 0


def validar_campos_obrigatorios_produto(dados):
    erros = []
    if "nome" not in dados:
        erros.append("Nome é obrigatório")
    if "preco" not in dados:
        erros.append("Preço é obrigatório")
    if "estoque" not in dados:
        erros.append("Estoque é obrigatório")
    return erros


def validar_preco_estoque(preco, estoque):
    erros = []
    if preco < 0:
        erros.append("Preço não pode ser negativo")
    if estoque < 0:
        erros.append("Estoque não pode ser negativo")
    return erros


def validar_nome_categoria_produto(nome, categoria):
    erros = []
    if len(nome) < NOME_PRODUTO_MIN_LEN:
        erros.append("Nome muito curto")
    if len(nome) > NOME_PRODUTO_MAX_LEN:
        erros.append("Nome muito longo")
    if categoria not in CATEGORIAS_VALIDAS:
        erros.append("Categoria inválida. Válidas: " + str(CATEGORIAS_VALIDAS))
    return erros
