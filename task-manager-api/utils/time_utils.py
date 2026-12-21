from datetime import datetime, timezone


def utcnow():
    """Datetime naive em UTC, compatível com as colunas DateTime já gravadas no banco."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
