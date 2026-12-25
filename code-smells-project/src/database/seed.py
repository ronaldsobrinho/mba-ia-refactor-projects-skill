import secrets

from werkzeug.security import generate_password_hash

from ..config.settings import Settings
from ..constants import PAPEL_ADMIN, PAPEL_CLIENTE

PRODUTOS_SEED = [
    ("Notebook Gamer", "Notebook potente para jogos", 5999.99, 10, "informatica"),
    ("Mouse Wireless", "Mouse sem fio ergonômico", 89.90, 50, "informatica"),
    ("Teclado Mecânico", "Teclado mecânico RGB", 299.90, 30, "informatica"),
    ("Monitor 27''", "Monitor 27 polegadas 144hz", 1899.90, 15, "informatica"),
    ("Headset Gamer", "Headset com microfone", 199.90, 25, "informatica"),
    ("Cadeira Gamer", "Cadeira ergonômica", 1299.90, 8, "moveis"),
    ("Webcam HD", "Webcam 1080p", 249.90, 20, "informatica"),
    ("Hub USB", "Hub USB 3.0 7 portas", 79.90, 40, "informatica"),
    ("SSD 1TB", "SSD NVMe 1TB", 449.90, 35, "informatica"),
    ("Camiseta Dev", "Camiseta estampa código", 59.90, 100, "vestuario"),
]


def _hash_seed(senha):
    # Sem a variável de ambiente a conta recebe uma senha aleatória que ninguém conhece.
    return generate_password_hash(senha or secrets.token_urlsafe(32))


def popular_se_vazio(db):
    with db:
        if db.execute("SELECT COUNT(*) FROM produtos").fetchone()[0] == 0:
            db.executemany(
                "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
                PRODUTOS_SEED,
            )

        if db.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
            usuarios_seed = [
                ("Admin", "admin@loja.com", _hash_seed(Settings.ADMIN_SEED_PASSWORD), PAPEL_ADMIN),
                ("João Silva", "joao@email.com", _hash_seed(Settings.USER_SEED_PASSWORD), PAPEL_CLIENTE),
                ("Maria Santos", "maria@email.com", _hash_seed(Settings.USER_SEED_PASSWORD), PAPEL_CLIENTE),
            ]
            db.executemany(
                "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
                usuarios_seed,
            )
