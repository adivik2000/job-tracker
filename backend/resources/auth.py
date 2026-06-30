import logging
from flask_jwt_extended import create_access_token, create_refresh_token, get_jwt_identity, jwt_required
from flask_restful import Resource, reqparse
from flask_security.utils import hash_password, verify_password

from database import db
from models import User, Role

logger = logging.getLogger(__name__)

register_parser = reqparse.RequestParser()
register_parser.add_argument('email', type=str, required=True, help='Email is required')
register_parser.add_argument('password', type=str, required=True, help='Password is required')
register_parser.add_argument('username', type=str, required=False)

login_parser = reqparse.RequestParser()
login_parser.add_argument('email', type=str, required=True, help='Email is required')
login_parser.add_argument('password', type=str, required=True, help='Password is required')


class RegisterAPI(Resource):
    def post(self):
        args = register_parser.parse_args()
        email = args['email']
        password = args['password']
        username = args.get('username') or email.split('@')[0]

        if User.query.filter_by(email=email).first():
            return {'message': 'Email already registered'}, 409

        user_role = Role.query.filter_by(name='user').first()
        if not user_role:
            return {'message': 'User role not found. Run seed.py first.'}, 500

        from app import user_datastore
        user = user_datastore.create_user(
            email=email,
            username=username,
            password=hash_password(password),
            roles=[user_role],
        )
        db.session.commit()
        logger.info('New user registered: %s (id=%s)', email, user.id)

        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': {'id': user.id, 'email': user.email, 'username': user.username},
        }, 201


class LoginAPI(Resource):
    def post(self):
        args = login_parser.parse_args()
        email = args['email']
        password = args['password']

        user = User.query.filter_by(email=email).first()
        if not user or not verify_password(password, user.password):
            return {'message': 'Invalid email or password'}, 401
        if not user.active:
            return {'message': 'Account is disabled'}, 403

        logger.info('Login: %s', email)
        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': {'id': user.id, 'email': user.email, 'username': user.username},
        }, 200


class RefreshAPI(Resource):
    @jwt_required(refresh=True)
    def post(self):
        user_id = get_jwt_identity()
        access_token = create_access_token(identity=user_id)
        return {'access_token': access_token}, 200
