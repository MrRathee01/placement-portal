from extensions import db
from datetime import datetime

class Application(db.Model):
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    job_position_id = db.Column(db.Integer, db.ForeignKey('job_positions.id'), nullable=False)
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='applied')  # applied, interview_scheduled, shortlisted, selected, rejected
    remarks = db.Column(db.Text)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Interview fields
    interview_date = db.Column(db.DateTime, nullable=True)
    interview_mode = db.Column(db.String(50), nullable=True)  # Online, In-person, Phone
    interview_link = db.Column(db.String(300), nullable=True)  # meet/zoom link or venue
    interview_notes = db.Column(db.Text, nullable=True)  # notes from the company after interview
    
    # Unique constraint — prevent duplicate applications
    __table_args__ = (
        db.UniqueConstraint('student_id', 'job_position_id', name='unique_student_drive_application'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'job_position_id': self.job_position_id,
            'student_name': self.student.full_name if self.student else None,
            'student_branch': self.student.branch if self.student else None,
            'student_cgpa': self.student.cgpa if self.student else None,
            'job_title': self.job_position.job_title if self.job_position else None,
            'company_name': self.job_position.company.company_name if self.job_position and self.job_position.company else None,
            'application_date': self.application_date.isoformat() if self.application_date else None,
            'status': self.status,
            'remarks': self.remarks,
            'interview_date': self.interview_date.isoformat() if self.interview_date else None,
            'interview_mode': self.interview_mode,
            'interview_link': self.interview_link,
            'interview_notes': self.interview_notes,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
