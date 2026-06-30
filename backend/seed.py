"""
Run once to set up the user role and a demo account.
    python seed.py
"""
from app import app, user_datastore
from database import db
from models import Role, User
from flask_security.utils import hash_password


def seed():
    with app.app_context():
        user_role = Role.query.filter_by(name='user').first()
        if not user_role:
            user_role = Role(name='user', description='Regular user')
            db.session.add(user_role)
            db.session.commit()
            print('Created role: user')

        if not User.query.filter_by(email='demo@jobtracker.local').first():
            user_datastore.create_user(
                email='demo@jobtracker.local',
                username='demo',
                password=hash_password('demo123'),
                roles=[user_role],
            )
            db.session.commit()
            print('Created demo user: demo@jobtracker.local / demo123')

        print('\nSeed complete.')


if __name__ == '__main__':
    seed()
