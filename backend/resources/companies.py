import logging
from flask_jwt_extended import jwt_required
from flask_restful import Resource, reqparse, fields, marshal_with

from database import db
from models import Company

logger = logging.getLogger(__name__)

company_fields = {
    'id': fields.Integer,
    'name': fields.String,
    'website': fields.String,
    'notes': fields.String,
}

company_parser = reqparse.RequestParser()
company_parser.add_argument('name', type=str, required=True, help='Company name is required')
company_parser.add_argument('website', type=str, required=False)
company_parser.add_argument('notes', type=str, required=False)


class CompanyListAPI(Resource):
    @jwt_required()
    @marshal_with(company_fields)
    def get(self):
        return Company.query.order_by(Company.name).all(), 200

    @jwt_required()
    @marshal_with(company_fields)
    def post(self):
        args = company_parser.parse_args()
        company = Company(**args)
        db.session.add(company)
        db.session.commit()
        logger.info('Company created: %s (id=%s)', company.name, company.id)
        return company, 201


class CompanyAPI(Resource):
    @jwt_required()
    @marshal_with(company_fields)
    def get(self, company_id):
        return db.get_or_404(Company, company_id), 200

    @jwt_required()
    @marshal_with(company_fields)
    def put(self, company_id):
        company = db.get_or_404(Company, company_id)
        args = company_parser.parse_args()
        for key, value in args.items():
            if value is not None:
                setattr(company, key, value)
        db.session.commit()
        return company, 200

    @jwt_required()
    def delete(self, company_id):
        company = db.get_or_404(Company, company_id)
        db.session.delete(company)
        db.session.commit()
        return {'message': 'Company deleted'}, 200
