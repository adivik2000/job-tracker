import logging
from flask import Flask
from flask_cors import CORS
from flask_security import Security, SQLAlchemyUserDatastore
from flask_jwt_extended import JWTManager
from flask_mail import Mail

from database import db
from config import LocalDevelopmentConfig
from models import User, Role
import workers

mail = Mail()


def _configure_logging():
    # Use one shared log format so all backend messages look the same.
    fmt = logging.Formatter('[%(asctime)s] %(levelname)s %(name)s: %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
    handler = logging.StreamHandler()
    handler.setFormatter(fmt)

    for name in ('resources.auth', 'resources.applications', 'resources.companies',
                 'resources.interviews', 'resources.analytics', 'tasks'):
        log = logging.getLogger(name)
        log.setLevel(logging.INFO)
        log.addHandler(handler)
        log.propagate = False

    logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
    logging.getLogger('werkzeug').setLevel(logging.WARNING)


def create_app():
    _configure_logging()
    app = Flask(__name__)
    app.config.from_object(LocalDevelopmentConfig)

    # Set up the database and mail extension before any routes use them.
    db.init_app(app)
    mail.init_app(app)

    with app.app_context():
        db.create_all()

    # Flask-Security manages users and roles for the app.
    _user_datastore = SQLAlchemyUserDatastore(db, User, Role)
    Security(app, _user_datastore)

    # JWT is used for all API requests from the Vue frontend.
    jwt = JWTManager(app)

    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_data):
        # Load the logged-in user from the token subject.
        user_id = int(jwt_data['sub'])
        return db.session.get(User, user_id)

    # Share the same Celery instance with the worker process.
    celery = workers.celery
    celery.conf.update(
        broker_url=app.config['CELERY_BROKER_URL'],
        result_backend=app.config['CELERY_RESULT_BACKEND'],
    )
    celery.Task = workers.ContextTask

    # Schedule reminder jobs that run automatically in the background.
    from celery.schedules import crontab
    celery.conf.beat_schedule = {
        'daily-follow-up-check': {
            'task': 'tasks.check_follow_ups',
            'schedule': crontab(hour=9, minute=0),
        },
        'weekly-cold-digest': {
            'task': 'tasks.send_cold_digest',
            'schedule': crontab(hour=9, minute=0, day_of_week=1),
        },
    }
    celery.conf.timezone = 'Asia/Kolkata'

    # Allow the Vue app to call the API routes from the browser.
    CORS(app, resources={
        r'/api/*': {'origins': '*'},
        r'/apilogin': {'origins': '*'},
        r'/apiregister': {'origins': '*'},
    })

    # Register all API endpoints in one place.
    from resources import register_resources
    register_resources(app)

    return app, _user_datastore


app, user_datastore = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
