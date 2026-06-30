import logging
import datetime
from workers import celery
from flask_mail import Message

logger = logging.getLogger(__name__)


@celery.task
def send_follow_up_reminder(application_id):
    # Import inside the task so Celery does not create circular imports.
    from app import app, mail
    from models import Application
    from database import db

    with app.app_context():
        app_obj = db.session.get(Application, application_id)
        if not app_obj:
            logger.warning('send_follow_up_reminder: application %s not found', application_id)
            return

        body = f"""Hi {app_obj.user.username},

This is a reminder to follow up on your application.

  Company:  {app_obj.company_name}
  Role:     {app_obj.role_title}
  Applied:  {app_obj.date_applied}
  Stage:    {app_obj.stage}

Good luck!

— Job Tracker
"""
        msg = Message(
            subject=f'Follow-up reminder: {app_obj.role_title} at {app_obj.company_name}',
            recipients=[app_obj.user.email],
            body=body,
        )
        mail.send(msg)
        logger.info('Follow-up reminder sent for application %s', application_id)


@celery.task
def check_follow_ups():
    """Periodic task (daily at 9am). Sends reminders for applications whose follow_up_date is today."""
    # This job only queues reminders; the actual email send happens in the helper task.
    from app import app, mail
    from models import Application
    from database import db

    with app.app_context():
        today = datetime.date.today()
        due = Application.query.filter(
            Application.follow_up_date == today,
            Application.stage.notin_(['Offer', 'Rejected', 'Ghosted']),
        ).all()

        for app_obj in due:
            send_follow_up_reminder.delay(app_obj.id)

        logger.info('check_follow_ups: queued reminders for %d applications', len(due))


@celery.task
def send_cold_digest():
    """Periodic task (weekly, Monday 9am). Sends digest of applications going cold (no update in 7+ days)."""
    # Build one digest email per user so the message stays personal and simple.
    from app import app, mail
    from models import Application, User
    from database import db

    with app.app_context():
        cold_cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=7)

        # Group cold applications by user
        users = User.query.all()
        for user in users:
            cold_apps = Application.query.filter(
                Application.user_id == user.id,
                Application.stage.notin_(['Offer', 'Rejected', 'Ghosted']),
                Application.updated_at < cold_cutoff,
            ).all()

            if not cold_apps:
                continue

            lines = '\n'.join(
                f"  - {a.company_name} ({a.role_title}) — {a.stage}, last updated {a.updated_at.strftime('%d %b')}"
                for a in cold_apps
            )
            body = f"""Hi {user.username},

The following applications haven't had any updates in over 7 days:

{lines}

Consider following up or moving them to Ghosted.

— Job Tracker
"""
            msg = Message(
                subject=f'Weekly digest: {len(cold_apps)} application(s) going cold',
                recipients=[user.email],
                body=body,
            )
            mail.send(msg)
            logger.info('Cold digest sent to %s (%d cold apps)', user.email, len(cold_apps))
