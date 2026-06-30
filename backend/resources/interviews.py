import logging
import datetime
from flask import request
from flask_jwt_extended import jwt_required, current_user
from flask_restful import Resource, fields, marshal_with

from database import db
from models import Application, InterviewRound, ROUND_TYPES, ROUND_OUTCOMES

logger = logging.getLogger(__name__)

round_fields = {
    'id': fields.Integer,
    'application_id': fields.Integer,
    'round_type': fields.String,
    'scheduled_at': fields.DateTime(dt_format='iso8601'),
    'notes': fields.String,
    'outcome': fields.String,
}


def _owned_application(application_id):
    # Interview rounds are nested under one application, so ownership matters.
    app = db.get_or_404(Application, application_id)
    if app.user_id != current_user.id:
        return None
    return app


class InterviewRoundListAPI(Resource):
    @jwt_required()
    @marshal_with(round_fields)
    def post(self, application_id):
        app = _owned_application(application_id)
        if app is None:
            return {'message': 'Not found'}, 404

        # Use safe defaults so the form can send a partial payload.
        data = request.get_json() or {}
        round_type = data.get('round_type', 'Phone Screen')
        if round_type not in ROUND_TYPES:
            return {'message': f'round_type must be one of: {", ".join(ROUND_TYPES)}'}, 400

        scheduled_at = data.get('scheduled_at')
        interview_round = InterviewRound(
            application_id=application_id,
            round_type=round_type,
            scheduled_at=datetime.datetime.fromisoformat(scheduled_at) if scheduled_at else None,
            notes=data.get('notes'),
            outcome=data.get('outcome', 'Pending'),
        )
        db.session.add(interview_round)
        db.session.commit()
        logger.info('Interview round added: app %s, type=%s', application_id, round_type)
        return interview_round, 201


class InterviewRoundAPI(Resource):
    @jwt_required()
    @marshal_with(round_fields)
    def put(self, application_id, round_id):
        app = _owned_application(application_id)
        if app is None:
            return {'message': 'Not found'}, 404

        # Verify the round belongs to the same application before editing it.
        round_obj = db.get_or_404(InterviewRound, round_id)
        if round_obj.application_id != application_id:
            return {'message': 'Not found'}, 404

        data = request.get_json() or {}
        if 'round_type' in data:
            round_obj.round_type = data['round_type']
        if 'outcome' in data:
            if data['outcome'] not in ROUND_OUTCOMES:
                return {'message': f'outcome must be one of: {", ".join(ROUND_OUTCOMES)}'}, 400
            round_obj.outcome = data['outcome']
        if 'notes' in data:
            round_obj.notes = data['notes']
        if 'scheduled_at' in data:
            scheduled_at = data['scheduled_at']
            round_obj.scheduled_at = datetime.datetime.fromisoformat(scheduled_at) if scheduled_at else None

        db.session.commit()
        return round_obj, 200

    @jwt_required()
    def delete(self, application_id, round_id):
        app = _owned_application(application_id)
        if app is None:
            return {'message': 'Not found'}, 404

        round_obj = db.get_or_404(InterviewRound, round_id)
        if round_obj.application_id != application_id:
            return {'message': 'Not found'}, 404

        db.session.delete(round_obj)
        db.session.commit()
        return {'message': 'Interview round deleted'}, 200
