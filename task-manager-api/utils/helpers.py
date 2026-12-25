import re

STATUS_PENDING = 'pending'
STATUS_IN_PROGRESS = 'in_progress'
STATUS_DONE = 'done'
STATUS_CANCELLED = 'cancelled'
VALID_STATUSES = [STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_DONE, STATUS_CANCELLED]
CLOSED_STATUSES = (STATUS_DONE, STATUS_CANCELLED)

ROLE_USER = 'user'
ROLE_ADMIN = 'admin'
ROLE_MANAGER = 'manager'
VALID_ROLES = [ROLE_USER, ROLE_ADMIN, ROLE_MANAGER]

PRIORITY_LABELS = {1: 'critical', 2: 'high', 3: 'medium', 4: 'low', 5: 'minimal'}
MIN_PRIORITY = min(PRIORITY_LABELS)
MAX_PRIORITY = max(PRIORITY_LABELS)
DEFAULT_PRIORITY = 3
HIGH_PRIORITY_LIMIT = 2
RECENT_ACTIVITY_DAYS = 7

MAX_TITLE_LENGTH = 200
MIN_TITLE_LENGTH = 3
MIN_PASSWORD_LENGTH = 4
MAX_NAME_LENGTH = 100
MAX_EMAIL_LENGTH = 150
MAX_CATEGORY_DESCRIPTION_LENGTH = 300
MAX_TAGS_LENGTH = 500
DEFAULT_COLOR = '#000000'
DUE_DATE_FORMAT = '%Y-%m-%d'

EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+')
COLOR_PATTERN = re.compile(r'#(?:[0-9a-fA-F]{3}){1,2}')


def format_date(date_obj):
    return str(date_obj) if date_obj else None


def calculate_percentage(part, total):
    if total == 0:
        return 0
    return round((part / total) * 100, 2)


def validate_email(email):
    return bool(EMAIL_PATTERN.fullmatch(email))
