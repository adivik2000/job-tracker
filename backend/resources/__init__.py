from flask import request, jsonify
from flask_restful import Api
from flask_jwt_extended import jwt_required

from scraper import scrape_jd


def register_resources(app):
    api = Api(app)

    # Import here to avoid circular imports while the app is starting up.
    from resources.auth import LoginAPI, RegisterAPI, RefreshAPI
    from resources.applications import ApplicationListAPI, ApplicationAPI
    from resources.companies import CompanyListAPI, CompanyAPI
    from resources.interviews import InterviewRoundListAPI, InterviewRoundAPI
    from resources.analytics import AnalyticsAPI

    api.add_resource(LoginAPI, '/apilogin')
    api.add_resource(RegisterAPI, '/apiregister')
    api.add_resource(RefreshAPI, '/api/refresh')

    api.add_resource(ApplicationListAPI, '/api/applications')
    api.add_resource(ApplicationAPI, '/api/applications/<int:application_id>')

    api.add_resource(CompanyListAPI, '/api/companies')
    api.add_resource(CompanyAPI, '/api/companies/<int:company_id>')

    api.add_resource(
        InterviewRoundListAPI,
        '/api/applications/<int:application_id>/interviews',
    )
    api.add_resource(
        InterviewRoundAPI,
        '/api/applications/<int:application_id>/interviews/<int:round_id>',
    )

    api.add_resource(AnalyticsAPI, '/api/analytics')

    # Scraper stays as a plain route because it is just one small JSON endpoint.
    @app.route('/api/scrape', methods=['POST'])
    @jwt_required()
    def scrape():
        data = request.get_json() or {}
        url = data.get('url', '').strip()
        if not url:
            return jsonify({'error': 'url is required'}), 400
        result = scrape_jd(url)
        return jsonify(result), 200
