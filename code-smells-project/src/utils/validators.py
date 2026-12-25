from ..middlewares.errors import AppError

NOME_MIN_LENGTH = 2
NOME_MAX_LENGTH = 200
CATEGORIAS_VALIDAS = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")
STATUS_PEDIDO_VALIDOS = ("pendente", "aprovado", "enviado", "entregue", "cancelado")


def validar_produto(dados):
    if not dados:
        raise AppError("Dados inválidos")
    if "nome" not in dados:
        raise AppError("Nome é obrigatório")
    if "preco" not in dados:
        raise AppError("Preço é obrigatório")
    if "estoque" not in dados:
        raise AppError("Estoque é obrigatório")

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    categoria = dados.get("categoria", "geral")

    try:
        preco = float(dados["preco"])
        estoque = int(dados["estoque"])
    except (TypeError, ValueError):
        raise AppError("Preço e estoque devem ser numéricos")

    if preco < 0:
        raise AppError("Preço não pode ser negativo")
    if estoque < 0:
        raise AppError("Estoque não pode ser negativo")
    if len(nome) < NOME_MIN_LENGTH:
        raise AppError("Nome muito curto")
    if len(nome) > NOME_MAX_LENGTH:
        raise AppError("Nome muito longo")
    if categoria not in CATEGORIAS_VALIDAS:
        raise AppError("Categoria inválida. Válidas: " + str(list(CATEGORIAS_VALIDAS)))

    return {
        "nome": nome,
        "descricao": descricao,
        "preco": preco,
        "estoque": estoque,
        "categoria": categoria,
    }


def validar_itens_pedido(itens):
    if not itens or len(itens) == 0:
        raise AppError("Pedido deve ter pelo menos 1 item")

    validados = []
    for item in itens:
        try:
            produto_id = int(item["produto_id"])
            quantidade = int(item["quantidade"])
        except (KeyError, TypeError, ValueError):
            raise AppError("Item de pedido inválido: produto_id e quantidade são obrigatórios e numéricos")
        if quantidade <= 0:
            raise AppError("Quantidade deve ser maior que zero")
        validados.append({"produto_id": produto_id, "quantidade": quantidade})
    return validados
