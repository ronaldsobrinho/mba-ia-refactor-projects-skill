import logging
import smtplib
from email.message import EmailMessage

from flask import current_app

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, email_host, email_port, email_user, email_password):
        self.email_host = email_host
        self.email_port = email_port
        self.email_user = email_user
        self.email_password = email_password

    def send_email(self, to, subject, body):
        if not self.email_user or not self.email_password:
            logger.info("SMTP não configurado; notificação apenas registrada para %s: %s", to, subject)
            return False

        try:
            message = EmailMessage()
            message['From'] = self.email_user
            message['To'] = to
            message['Subject'] = ' '.join(subject.split())
            message.set_content(body)
            with smtplib.SMTP(self.email_host, self.email_port) as server:
                server.starttls()
                server.login(self.email_user, self.email_password)
                server.send_message(message)
        except (smtplib.SMTPException, OSError, ValueError):
            logger.exception("Erro ao enviar email para %s", to)
            return False

        logger.info("Email enviado para %s", to)
        return True

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\nPrioridade: {task.priority}\nStatus: {task.status}"
        self.send_email(user.email, subject, body)


def get_notification_service():
    if 'notification_service' not in current_app.extensions:
        config = current_app.config
        current_app.extensions['notification_service'] = NotificationService(
            config['EMAIL_HOST'], config['EMAIL_PORT'], config['EMAIL_USER'], config['EMAIL_PASSWORD']
        )
    return current_app.extensions['notification_service']
