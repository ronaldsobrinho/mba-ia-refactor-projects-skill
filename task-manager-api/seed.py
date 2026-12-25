"""Script para popular o banco com dados iniciais"""
import logging
import secrets

from app import app, db
from database import utcnow
from models.task import Task
from models.user import User
from models.category import Category
from datetime import timedelta
from utils.helpers import (
    ROLE_ADMIN, ROLE_MANAGER, ROLE_USER, STATUS_CANCELLED, STATUS_DONE, STATUS_IN_PROGRESS, STATUS_PENDING,
)

logger = logging.getLogger(__name__)

def _seed_password(name):
    # Sem a variável de ambiente a conta recebe uma senha aleatória que ninguém conhece.
    return app.config[name] or secrets.token_urlsafe(32)


def seed_data():
    with app.app_context():

        db.session.execute(db.delete(Task))
        db.session.execute(db.delete(User))
        db.session.execute(db.delete(Category))

        admin = User()
        admin.name = 'João Silva'
        admin.email = 'joao@email.com'
        admin.set_password(_seed_password('ADMIN_SEED_PASSWORD'))
        admin.role = ROLE_ADMIN
        db.session.add(admin)

        regular_user = User()
        regular_user.name = 'Maria Santos'
        regular_user.email = 'maria@email.com'
        regular_user.set_password(_seed_password('USER_SEED_PASSWORD'))
        regular_user.role = ROLE_USER
        db.session.add(regular_user)

        manager = User()
        manager.name = 'Pedro Oliveira'
        manager.email = 'pedro@email.com'
        manager.set_password(_seed_password('USER_SEED_PASSWORD'))
        manager.role = ROLE_MANAGER
        db.session.add(manager)

        backend = Category()
        backend.name = 'Backend'
        backend.description = 'Tarefas de backend'
        backend.color = '#3498db'
        db.session.add(backend)

        frontend = Category()
        frontend.name = 'Frontend'
        frontend.description = 'Tarefas de frontend'
        frontend.color = '#2ecc71'
        db.session.add(frontend)

        devops = Category()
        devops.name = 'DevOps'
        devops.description = 'Tarefas de infraestrutura'
        devops.color = '#e74c3c'
        db.session.add(devops)

        bug = Category()
        bug.name = 'Bug'
        bug.description = 'Correção de bugs'
        bug.color = '#e67e22'
        db.session.add(bug)

        # flush gera os ids usados pelas tasks; o seed inteiro é uma transação só.
        db.session.flush()

        tasks_data = [
            {'title': 'Implementar autenticação JWT', 'description': 'Adicionar autenticação real com JWT', 'status': STATUS_PENDING, 'priority': 1, 'user_id': admin.id, 'category_id': backend.id, 'due_date': utcnow() - timedelta(days=3)},
            {'title': 'Criar tela de login', 'description': 'Tela de login responsiva', 'status': STATUS_IN_PROGRESS, 'priority': 2, 'user_id': regular_user.id, 'category_id': frontend.id, 'due_date': utcnow() + timedelta(days=5)},
            {'title': 'Configurar CI/CD', 'description': 'Pipeline com GitHub Actions', 'status': STATUS_DONE, 'priority': 2, 'user_id': manager.id, 'category_id': devops.id, 'tags': 'devops,ci,github'},
            {'title': 'Corrigir bug no filtro de busca', 'description': 'Filtro não funciona com caracteres especiais', 'status': STATUS_PENDING, 'priority': 1, 'user_id': admin.id, 'category_id': bug.id, 'due_date': utcnow() - timedelta(days=1)},
            {'title': 'Adicionar paginação na API', 'description': 'Endpoints retornam todos os registros', 'status': STATUS_PENDING, 'priority': 3, 'user_id': admin.id, 'category_id': backend.id, 'due_date': utcnow() + timedelta(days=10)},
            {'title': 'Escrever testes unitários', 'description': 'Cobertura mínima de 80%', 'status': STATUS_PENDING, 'priority': 2, 'user_id': regular_user.id, 'category_id': backend.id},
            {'title': 'Documentar API com Swagger', 'description': 'Gerar documentação automática', 'status': STATUS_CANCELLED, 'priority': 4, 'user_id': manager.id, 'category_id': backend.id},
            {'title': 'Refatorar models', 'description': 'Melhorar organização dos models', 'status': STATUS_IN_PROGRESS, 'priority': 3, 'user_id': regular_user.id, 'category_id': backend.id, 'tags': 'refactor,tech-debt'},
            {'title': 'Configurar monitoramento', 'description': 'Prometheus + Grafana', 'status': STATUS_PENDING, 'priority': 4, 'user_id': manager.id, 'category_id': devops.id, 'due_date': utcnow() + timedelta(days=20)},
            {'title': 'Melhorar validações de input', 'description': 'Usar marshmallow ou pydantic', 'status': STATUS_PENDING, 'priority': 3, 'user_id': admin.id, 'category_id': backend.id, 'tags': 'improvement,validation'},
        ]

        for task_data in tasks_data:
            db.session.add(Task(**task_data))

        db.session.commit()
        logger.info("Seed concluído com sucesso!")
        logger.info("  %s usuários", User.count_all())
        logger.info("  %s categorias", Category.count_all())
        logger.info("  %s tasks", Task.count_all())

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    seed_data()
