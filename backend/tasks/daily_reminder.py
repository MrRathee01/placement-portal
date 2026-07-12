from utils.mail import send_email
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

def send_daily_reminders(app):
    """Send daily email reminders to students about upcoming application deadlines."""
    with app.app_context():
        from models import Application, Student, JobPosition, User
        
        # Find drives with deadlines 
        now = datetime.utcnow()
        upcoming_drives = JobPosition.query.filter(
            JobPosition.status == 'approved',
            JobPosition.application_deadline != None,
            JobPosition.application_deadline >= now
        ).all()
        
        if not upcoming_drives:
            logger.info("No upcoming deadlines to remind about.")
            return
        
        # Get all active students
        students = Student.query.filter_by(is_blacklisted=False).all()
        
        emails_sent = 0
        for student in students:
            user = User.query.get(student.user_id)
            if not user or not user.is_active:
                continue
            
            # Check which drives the student hasn't applied to yet
            relevant_drives = []
            for drive in upcoming_drives:
                existing = Application.query.filter_by(
                    student_id=student.id,
                    job_position_id=drive.id
                ).first()
                if not existing:
                    relevant_drives.append(drive)
            
            if not relevant_drives:
                continue
            
            # Build email body
            drive_list = ""
            for drive in relevant_drives:
                deadline_str = drive.application_deadline.strftime('%d %b %Y') if drive.application_deadline else 'N/A'
                drive_list += f"  - {drive.job_title} at {drive.company.company_name} (Deadline: {deadline_str})\n"
            
            body = f"""Hi {student.full_name},

The following placement drives have upcoming deadlines:

{drive_list}
Don't miss out! Apply before the deadline.

Best regards,
Placement Portal
"""
            
            send_email(
                subject="⏰ Upcoming Placement Drive Deadlines",
                recipients=[user.email],
                body=body
            )
            emails_sent += 1
        
        logger.info(f"✅ Daily reminders sent to {emails_sent} students")
