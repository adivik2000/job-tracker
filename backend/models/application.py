import datetime
from database import db

SOURCES = ['LinkedIn', 'Referral', 'Cold Email', 'Direct', 'Other']
STAGES = ['Applied', 'Responded', 'Interview 1', 'Interview 2', 'Offer', 'Rejected', 'Ghosted']
TERMINAL_STAGES = {'Offer', 'Rejected', 'Ghosted'}

ROUND_TYPES = ['Phone Screen', 'Technical', 'System Design', 'HR', 'Final', 'Other']
ROUND_OUTCOMES = ['Pending', 'Passed', 'Failed']


class Application(db.Model):
    __tablename__ = 'application'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    # company_name is the ground truth — stored even without a Company record
    company_name = db.Column(db.String(200), nullable=False)
    # company_id links to a Company record if the user creates one
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=True)

    role_title = db.Column(db.String(200), nullable=False)
    jd_url = db.Column(db.String(1000))
    source = db.Column(db.String(50), nullable=False, default='Other')
    stage = db.Column(db.String(50), nullable=False, default='Applied')
    date_applied = db.Column(db.Date, nullable=False, default=datetime.date.today)
    notes = db.Column(db.Text)
    follow_up_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = db.relationship('User', back_populates='applications')
    company = db.relationship('Company', back_populates='applications')
    interview_rounds = db.relationship(
        'InterviewRound',
        back_populates='application',
        cascade='all, delete-orphan',
        lazy='subquery',
        order_by='InterviewRound.created_at',
    )

    @property
    def is_cold(self):
        if self.stage in TERMINAL_STAGES:
            return False
        days_since = (datetime.datetime.utcnow() - self.updated_at).days
        return days_since >= 7


class InterviewRound(db.Model):
    __tablename__ = 'interview_round'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    application_id = db.Column(db.Integer, db.ForeignKey('application.id'), nullable=False)
    round_type = db.Column(db.String(50), nullable=False, default='Phone Screen')
    scheduled_at = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    outcome = db.Column(db.String(20), nullable=False, default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    application = db.relationship('Application', back_populates='interview_rounds')
