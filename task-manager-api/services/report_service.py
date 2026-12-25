from datetime import timedelta

from database import utcnow
from models.category import Category
from models.task import Task
from models.user import User
from services import user_service
from utils.helpers import (
    HIGH_PRIORITY_LIMIT, PRIORITY_LABELS, RECENT_ACTIVITY_DAYS, STATUS_DONE, VALID_STATUSES,
    calculate_percentage,
)


def _status_breakdown(counts):
    return {status: counts.get(status, 0) for status in VALID_STATUSES}


def task_stats(owner_id):
    counts = Task.count_by_status(owner_id)
    total = sum(counts.values())
    overdue = sum(1 for task in Task.list_by_owner(owner_id) if task.is_overdue())
    return {
        'total': total,
        **_status_breakdown(counts),
        'overdue': overdue,
        'completion_rate': calculate_percentage(counts.get(STATUS_DONE, 0), total),
    }


def _overdue_tasks():
    now = utcnow()
    return [
        {
            'id': task.id,
            'title': task.title,
            'due_date': str(task.due_date),
            'days_overdue': (now - task.due_date).days,
        }
        for task in Task.list_by_owner()
        if task.is_overdue()
    ]


def _user_productivity():
    totals = Task.count_by_user()
    done = Task.count_by_user(status=STATUS_DONE)
    return [
        {
            'user_id': user.id,
            'user_name': user.name,
            'total_tasks': totals.get(user.id, 0),
            'completed_tasks': done.get(user.id, 0),
            'completion_rate': calculate_percentage(done.get(user.id, 0), totals.get(user.id, 0)),
        }
        for user in User.list_all()
    ]


def summary():
    priority_counts = Task.count_by_priority()
    since = utcnow() - timedelta(days=RECENT_ACTIVITY_DAYS)
    overdue = _overdue_tasks()
    return {
        'generated_at': str(utcnow()),
        'overview': {
            'total_tasks': Task.count_all(),
            'total_users': User.count_all(),
            'total_categories': Category.count_all(),
        },
        'tasks_by_status': _status_breakdown(Task.count_by_status()),
        'tasks_by_priority': {
            label: priority_counts.get(priority, 0) for priority, label in PRIORITY_LABELS.items()
        },
        'overdue': {
            'count': len(overdue),
            'tasks': overdue,
        },
        'recent_activity': {
            'tasks_created_last_7_days': Task.count_created_since(since),
            'tasks_completed_last_7_days': Task.count_completed_since(since),
        },
        'user_productivity': _user_productivity(),
    }


def user_report(user_id):
    user = user_service.get_user(user_id)
    tasks = Task.list_by_owner(user.id)
    counts = _status_breakdown(Task.count_by_status(user.id))
    return {
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
        },
        'statistics': {
            'total_tasks': len(tasks),
            **counts,
            'overdue': sum(1 for task in tasks if task.is_overdue()),
            'high_priority': sum(1 for task in tasks if task.priority <= HIGH_PRIORITY_LIMIT),
            'completion_rate': calculate_percentage(counts[STATUS_DONE], len(tasks)),
        }
    }
