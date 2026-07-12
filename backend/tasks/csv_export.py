import csv
import os
from utils.mail import send_email
import logging

logger = logging.getLogger(__name__)

def generate_csv_export_task(app, user_id):
    """Generate CSV export of student's application history and email it."""
    with app.app_context():
        from models import User, Student, Application
        from config import Config
        
        user = User.query.get(user_id)
        if not user or not user.student_profile:
            logger.error(f"User {user_id} not found or not a student")
            return {'status': 'error', 'message': 'User not found'}
        
        student = user.student_profile
        applications = Application.query.filter_by(student_id=student.id).all()
        
        # Generate CSV file
        filename = f"applications_{student.roll_number or student.id}_{user_id}.csv"
        filepath = os.path.join(Config.EXPORT_DIR, filename)
        
        # Ensure export directory exists
        os.makedirs(Config.EXPORT_DIR, exist_ok=True)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Student ID', 'Company Name', 'Drive Title', 'Application Status', 'Application Date', 'Remarks'])
            
            for app in applications:
                writer.writerow([
                    student.roll_number or student.id,
                    app.job_position.company.company_name if app.job_position and app.job_position.company else 'N/A',
                    app.job_position.job_title if app.job_position else 'N/A',
                    app.status,
                    app.application_date.strftime('%Y-%m-%d') if app.application_date else 'N/A',
                    app.remarks or ''
                ])
        
        # Send email with CSV attached
        send_email(
            subject="📄 Your Placement Application History (CSV Export)",
            recipients=[user.email],
            body=f"Hi {student.full_name},\n\nYour application history has been exported. Please find the CSV file attached.\n\nBest regards,\nPlacement Portal",
            attachments=[(filepath, 'text/csv')]
        )
        
        logger.info(f"✅ CSV export generated and emailed for student {student.full_name}")
        return {'status': 'success', 'filename': filename}
