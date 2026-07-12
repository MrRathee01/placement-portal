from extensions import db
from datetime import datetime

class JobPosition(db.Model):
    __tablename__ = 'job_positions'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    job_title = db.Column(db.String(150), nullable=False)
    job_description = db.Column(db.Text)
    eligibility_branch = db.Column(db.String(200))  # comma-separated branches
    eligibility_cgpa = db.Column(db.Float, default=0.0)  # minimum CGPA required
    eligibility_year = db.Column(db.Integer)  # target graduation year
    salary_package = db.Column(db.String(50))  # e.g. "6 LPA", "800000"
    location = db.Column(db.String(150))
    drive_type = db.Column(db.String(50), default='On-campus')  # On-campus, Off-campus
    application_deadline = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='pending')  # pending, approved, closed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    applications = db.relationship('Application', backref='job_position', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'company_id': self.company_id,
            'company_name': self.company.company_name if self.company else None,
            'job_title': self.job_title,
            'job_description': self.job_description,
            'eligibility_branch': self.eligibility_branch,
            'eligibility_cgpa': self.eligibility_cgpa,
            'eligibility_year': self.eligibility_year,
            'salary_package': self.salary_package,
            'location': self.location,
            'drive_type': self.drive_type,
            'application_deadline': self.application_deadline.isoformat() if self.application_deadline else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
