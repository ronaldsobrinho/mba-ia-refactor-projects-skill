from flask import current_app
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired


def _serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt='auth')


def issue_token(user_id):
    return _serializer().dumps({'sub': user_id})


def read_token(token):
    try:
        data = _serializer().loads(token, max_age=current_app.config['TOKEN_MAX_AGE'])
        return data['sub']
    except (BadSignature, SignatureExpired, KeyError, TypeError):
        return None
