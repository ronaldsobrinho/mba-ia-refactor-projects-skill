from flask import request

from middlewares.error_handler import AppError
from services.validators import INVALID_BODY, require_object


def read_json_object():
    # Sem Content-Type JSON o Flask segue respondendo 415; JSON malformado vira 400 no formato da API.
    try:
        data = request.get_json(silent=request.is_json)
    except RecursionError:
        # Aninhamento profundo demais não levanta ValueError, então o silent não cobre.
        raise AppError(INVALID_BODY)
    return require_object(data)
