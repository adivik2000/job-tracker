import logging
import datetime
from flask_jwt_extended import jwt_required, current_user
from flask_restful import Resource

from database import db
from models import Application, STAGES, SOURCES, TERMINAL_STAGES

logger = logging.getLogger(__name__)


class AnalyticsAPI(Resource):
    @jwt_required()
    def get(self):
        uid = current_user.id

        # Count how many applications the user has in each stage.
        funnel = {stage: Application.query.filter_by(user_id=uid, stage=stage).count() for stage in STAGES}
        total = sum(funnel.values())

        # Show which sources lead to replies and offers.
        source_breakdown = []
        for source in SOURCES:
            src_total = Application.query.filter_by(user_id=uid, source=source).count()
            if src_total == 0:
                continue
            # "Responded" means the application moved past the first stage.
            responded = Application.query.filter_by(user_id=uid, source=source)\
                .filter(Application.stage != 'Applied').count()
            offered = Application.query.filter_by(user_id=uid, source=source, stage='Offer').count()
            source_breakdown.append({
                'source': source,
                'total': src_total,
                'response_rate': round(responded / src_total * 100, 1),
                'offer_rate': round(offered / src_total * 100, 1),
            })

        # Find applications that have not been updated for at least 7 days.
        cold_cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=7)
        cold_apps = Application.query.filter(
            Application.user_id == uid,
            Application.stage.notin_(list(TERMINAL_STAGES)),
            Application.updated_at < cold_cutoff,
        ).order_by(Application.updated_at).all()

        return {
            'total': total,
            'funnel': funnel,
            'source_breakdown': source_breakdown,
            'cold_applications': [
                {
                    'id': a.id,
                    'company_name': a.company_name,
                    'role_title': a.role_title,
                    'stage': a.stage,
                    'days_cold': (datetime.datetime.utcnow() - a.updated_at).days,
                }
                for a in cold_apps
            ],
        }, 200
