from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from ..config.settings import Settings

_SALT = "auth"


def _serializer():
    return URLSafeTimedSerializer(Settings.SECRET_KEY, salt=_SALT)


def emitir(usuario_id):
    return _serializer().dumps({"sub": usuario_id})


def ler(token):
    try:
        dados = _serializer().loads(token, max_age=Settings.TOKEN_MAX_AGE)
    except (BadSignature, SignatureExpired):
        return None
    return dados.get("sub")
