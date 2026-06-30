from celery import Celery

celery = Celery(__name__)


class ContextTask(celery.Task):
    def __call__(self, *args, **kwargs):
        from app import app
        with app.app_context():
            return self.run(*args, **kwargs)
