import logging
import datetime
from flask import request
from flask_jwt_extended import jwt_required, current_user
from flask_restful import Resource, fields, marshal_with

from database import db
from models import Application, InterviewRound, STAGES, SOURCES

logger = logging.getLogger(__name__)

interview_round_fields = {
    'id': fields.Integer,
    'round_type': fields.String,
    'scheduled_at': fields.DateTime(dt_format='iso8601'),
    'notes': fields.String,
    'outcome': fields.String,
}

application_fields = {
    'id': fields.Integer,
    'company_name': fields.String,
    'company_id': fields.Integer,
    'role_title': fields.String,
    'jd_url': fields.String,
    'source': fields.String,
    'stage': fields.String,
    'date_applied': fields.String(attribute=lambda x: x.date_applied.isoformat() if x.date_applied else None),
    'follow_up_date': fields.String(attribute=lambda x: x.follow_up_date.isoformat() if x.follow_up_date else None),
    'notes': fields.String,
    'is_cold': fields.Boolean(attribute=lambda x: x.is_cold),
    'created_at': fields.DateTime(dt_format='iso8601'),
    'updated_at': fields.DateTime(dt_format='iso8601'),
    'interview_rounds': fields.List(fields.Nested(interview_round_fields)),
}


def _parse_application_body():
    # Validate the shared request body used by create and update.
    data = request.get_json()
    if not data:
        return None, ({'message': 'Request body required'}, 400)
    if not data.get('company_name', '').strip():
        return None, ({'message': 'company_name is required'}, 400)
    if not data.get('role_title', '').strip():
        return None, ({'message': 'role_title is required'}, 400)
    if data.get('source') and data['source'] not in SOURCES:
        return None, ({'message': f'source must be one of: {", ".join(SOURCES)}'}, 400)
    if data.get('stage') and data['stage'] not in STAGES:
        return None, ({'message': f'stage must be one of: {", ".join(STAGES)}'}, 400)
    return data, None


class ApplicationListAPI(Resource):
    @jwt_required()
    @marshal_with(application_fields)
    def get(self):
        # Each user only sees their own applications, newest first.
        stage_filter = request.args.get('stage')
        source_filter = request.args.get('source')

        query = Application.query.filter_by(user_id=current_user.id)\
            .order_by(Application.date_applied.desc())

        if stage_filter:
            query = query.filter_by(stage=stage_filter)
        if source_filter:
            query = query.filter_by(source=source_filter)

        return query.all(), 200

    @jwt_required()
    def post(self):
        data, err = _parse_application_body()
        if err:
            return err

        # Keep dates optional in the API, but always store a real date.
        date_applied = data.get('date_applied')
        follow_up_date = data.get('follow_up_date')

        application = Application(
            user_id=current_user.id,
            company_name=data['company_name'].strip(),
            company_id=data.get('company_id'),
            role_title=data['role_title'].strip(),
            jd_url=data.get('jd_url'),
            source=data.get('source', 'Other'),
            stage=data.get('stage', 'Applied'),
            date_applied=datetime.date.fromisoformat(date_applied) if date_applied else datetime.date.today(),
            follow_up_date=datetime.date.fromisoformat(follow_up_date) if follow_up_date else None,
            notes=data.get('notes'),
        )
        db.session.add(application)
        db.session.commit()
        logger.info('Application logged: %s at %s (id=%s)', application.role_title, application.company_name, application.id)

        return {'message': 'Application logged', 'id': application.id}, 201


class ApplicationAPI(Resource):
    def _owned_or_404(self, application_id):
        # Hide other users' records by returning 404 for ownership mismatch.
        application = db.get_or_404(Application, application_id)
        if application.user_id != current_user.id:
            return None
        return application

    @jwt_required()
    @marshal_with(application_fields)
    def get(self, application_id):
        app = self._owned_or_404(application_id)
        if app is None:
            return {'message': 'Not found'}, 404
        return app, 200

    @jwt_required()
    @marshal_with(application_fields)
    def put(self, application_id):
        app = self._owned_or_404(application_id)
        if app is None:
            return {'message': 'Not found'}, 404

        data, err = _parse_application_body()
        if err:
            return err

        # Update only the fields the form can edit.
        app.company_name = data['company_name'].strip()
        app.company_id = data.get('company_id', app.company_id)
        app.role_title = data['role_title'].strip()
        app.jd_url = data.get('jd_url', app.jd_url)
        app.source = data.get('source', app.source)
        app.stage = data.get('stage', app.stage)
        app.notes = data.get('notes', app.notes)

        date_applied = data.get('date_applied')
        if date_applied:
            app.date_applied = datetime.date.fromisoformat(date_applied)

        follow_up_date = data.get('follow_up_date')
        app.follow_up_date = datetime.date.fromisoformat(follow_up_date) if follow_up_date else None

        # Touch updated_at so the cold-app logic stays accurate after edits.
        app.updated_at = datetime.datetime.utcnow()
        db.session.commit()
        logger.info('Application %s updated (stage=%s)', application_id, app.stage)
        return app, 200

    @jwt_required()
    def delete(self, application_id):
        app = self._owned_or_404(application_id)
        if app is None:
            return {'message': 'Not found'}, 404
        db.session.delete(app)
        db.session.commit()
        logger.info('Application %s deleted', application_id)
        return {'message': 'Application deleted'}, 200
