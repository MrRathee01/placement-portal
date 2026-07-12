from extensions import db
from datetime import datetime

class Placement(db.Model):
    __tablename__ = 'placements'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    job_position_id = db.Column(db.Integer, db.ForeignKey('job_positions.id'), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    offer_date = db.Column(db.DateTime, default=datetime.utcnow)
    salary_package = db.Column(db.String(50))
    
    # Relationships
    student = db.relationship('Student', backref='placements')
    job_position = db.relationship('JobPosition', backref='placements')
    company = db.relationship('Company', backref='placements')
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'student_name': self.student.full_name if self.student else None,
            'job_position_id': self.job_position_id,
            'job_title': self.job_position.job_title if self.job_position else None,
            'company_id': self.company_id,
            'company_name': self.company.company_name if self.company else None,
            'offer_date': self.offer_date.isoformat() if self.offer_date else None,
            'salary_package': self.salary_package
        }
