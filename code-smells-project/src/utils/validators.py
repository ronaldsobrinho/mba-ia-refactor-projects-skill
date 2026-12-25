import math
import re

from ..middlewares.errors import AppError

NOME_MIN_LENGTH = 2
NOME_MAX_LENGTH = 200
TERMO_BUSCA_MAX_LENGTH = 1000  # o SQLite recusa padrões de LIKE acima de 50.000 bytes
CATEGORIAS_VALIDAS = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")
EMAIL_REGEX = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
INTEIRO_MAXIMO = 2**63 - 1  # maior inteiro que o SQLite armazena

_ERROS_DE_CONVERSAO = (KeyError, TypeError, ValueError, OverflowError)


def validar_objeto(dados):
    if not isinstance(dados, dict) or not dados:
        raise AppError("Dados inválidos")
    return dados


def objeto_ou_vazio(dados):
    """Para rotas em que corpo ausente é respondido campo a campo."""
    return validar_objeto(dados) if dados else {}


def _validar_texto(valor, campo):
    if not isinstance(valor, str):
        raise AppError(f"{campo} deve ser texto")
    try:
        valor.encode("utf-8")
    except UnicodeEncodeError:
        raise AppError(f"{campo} deve ser texto")
    return valor


def _numero(valor):
    if isinstance(valor, bool):
        raise ValueError("booleano não é número")
    numero = float(valor)
    if not math.isfinite(numero):
        raise ValueError("número não finito")
    return numero


def _numero_json(valor):
    """No corpo da requisição o número tem que vir como número, nunca como texto."""
    if not isinstance(valor, (int, float)):
        raise TypeError("não é um número")
    return valor


def _inteiro(valor):
    _numero_json(valor)
    if isinstance(valor, bool) or (isinstance(valor, float) and not valor.is_integer()):
        raise ValueError("não é um inteiro")
    numero = int(valor)
    if abs(numero) > INTEIRO_MAXIMO:
        raise ValueError("inteiro fora da faixa")
    return numero


def validar_produto(dados):
    validar_objeto(dados)
    if "nome" not in dados:
        raise AppError("Nome é obrigatório")
    if "preco" not in dados:
        raise AppError("Preço é obrigatório")
    if "estoque" not in dados:
        raise AppError("Estoque é obrigatório")

    nome = _validar_texto(dados["nome"], "Nome")
    descricao = _validar_texto(dados.get("descricao", ""), "Descrição")
    categoria = dados.get("categoria", "geral")

    try:
        preco = _numero(_numero_json(dados["preco"]))
        estoque = _inteiro(dados["estoque"])
    except _ERROS_DE_CONVERSAO:
        raise AppError("Preço e estoque devem ser numéricos")

    if preco < 0:
        raise AppError("Preço não pode ser negativo")
    if estoque < 0:
        raise AppError("Estoque não pode ser negativo")
    if len(nome.strip()) < NOME_MIN_LENGTH:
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


def validar_termo_busca(termo):
    if len(termo) > TERMO_BUSCA_MAX_LENGTH:
        raise AppError("Termo de busca muito longo")
    return termo


def validar_filtro_preco(valor):
    if not valor:
        return None
    try:
        return _numero(valor)
    except _ERROS_DE_CONVERSAO:
        raise AppError("preco_min e preco_max devem ser numéricos")


def validar_novo_usuario(dados):
    validar_objeto(dados)
    nome = dados.get("nome", "")
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    obrigatorios = "Nome, email e senha são obrigatórios"

    if not nome or not email or not senha:
        raise AppError(obrigatorios)
    _validar_texto(senha, "Senha")
    _validar_texto(nome, "Nome")
    _validar_texto(email, "Email")
    if not nome.strip() or not email.strip():
        raise AppError(obrigatorios)
    if not EMAIL_REGEX.fullmatch(email):
        raise AppError("Email inválido")

    return {"nome": nome, "email": email, "senha": senha}


def validar_login(dados):
    dados = objeto_ou_vazio(dados)
    email = dados.get("email", "")
    senha = dados.get("senha", "")

    if not email or not senha:
        raise AppError("Email e senha são obrigatórios")

    return _validar_texto(email, "Email"), _validar_texto(senha, "Senha")


def validar_usuario_id(valor):
    if not valor:
        raise AppError("Usuario ID é obrigatório")
    try:
        return _inteiro(valor)
    except _ERROS_DE_CONVERSAO:
        raise AppError("Usuario ID inválido")


def validar_itens_pedido(itens):
    if not itens:
        raise AppError("Pedido deve ter pelo menos 1 item")
    if not isinstance(itens, list):
        raise AppError("Itens deve ser uma lista")

    validados = []
    for item in itens:
        try:
            produto_id = _inteiro(item["produto_id"])
            quantidade = _inteiro(item["quantidade"])
        except _ERROS_DE_CONVERSAO:
            raise AppError("Item de pedido inválido: produto_id e quantidade são obrigatórios e numéricos")
        if quantidade <= 0:
            raise AppError("Quantidade deve ser maior que zero")
        validados.append({"produto_id": produto_id, "quantidade": quantidade})
    return validados
