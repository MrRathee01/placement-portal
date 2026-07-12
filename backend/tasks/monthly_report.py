from utils.mail import send_email
import logging
from datetime import datetime, timedelta
from flask import render_template

logger = logging.getLogger(__name__)

def generate_monthly_report(app):
    """Generate monthly placement activity report and send to admin via email."""
    with app.app_context():
        from models import User, Company, Student, JobPosition, Application, Placement
        
        # Calculate reporting period (previous month)
        now = datetime.utcnow()
        first_day_this_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        last_day_prev_month = first_day_this_month - timedelta(days=1)
        first_day_prev_month = last_day_prev_month.replace(day=1)
        
        month_name = first_day_prev_month.strftime('%B %Y')
        
        # Gather stats
        total_drives = JobPosition.query.filter(
            JobPosition.created_at >= first_day_prev_month,
            JobPosition.created_at <= last_day_prev_month
        ).count()
        
        total_applications = Application.query.filter(
            Application.application_date >= first_day_prev_month,
            Application.application_date <= last_day_prev_month
        ).count()
        
        total_selected = Application.query.filter(
            Application.status == 'selected',
            Application.updated_at >= first_day_prev_month,
            Application.updated_at <= last_day_prev_month
        ).count()
        
        total_placements = Placement.query.filter(
            Placement.offer_date >= first_day_prev_month,
            Placement.offer_date <= last_day_prev_month
        ).count()
        
        new_companies = Company.query.filter(
            Company.created_at >= first_day_prev_month,
            Company.created_at <= last_day_prev_month
        ).count()
        
        new_students = Student.query.filter(
            Student.created_at >= first_day_prev_month,
            Student.created_at <= last_day_prev_month
        ).count()
        
        # Overall stats
        overall_students = Student.query.count()
        overall_companies = Company.query.count()
        overall_placements = Placement.query.count()
        
        # Render HTML report
        try:
            html_report = render_template(
                'reports/monthly_report.html',
                month_name=month_name,
                total_drives=total_drives,
                total_applications=total_applications,
                total_selected=total_selected,
                total_placements=total_placements,
                new_companies=new_companies,
                new_students=new_students,
                overall_students=overall_students,
                overall_companies=overall_companies,
                overall_placements=overall_placements,
                generated_at=now.strftime('%d %b %Y, %I:%M %p')
            )
        except Exception as e:
            logger.error(f"Failed to render report template: {e}")
            # Fallback plain text report
            html_report = None
        
        # Build plain text body
        body = f"""Monthly Placement Activity Report — {month_name}

Drives Conducted: {total_drives}
Applications Received: {total_applications}
Students Selected: {total_selected}
Placements Made: {total_placements}
New Companies Registered: {new_companies}
New Students Registered: {new_students}

Overall Stats:
  Total Students: {overall_students}
  Total Companies: {overall_companies}
  Total Placements: {overall_placements}

Generated on: {now.strftime('%d %b %Y, %I:%M %p')}
"""
        
        # Send to admin
        admin_user = User.query.filter_by(role='admin').first()
        if admin_user:
            send_email(
                subject=f"📊 Monthly Placement Report — {month_name}",
                recipients=[admin_user.email],
                body=body,
                html=html_report
            )
            logger.info(f"✅ Monthly report for {month_name} sent to {admin_user.email}")
        else:
            logger.warning("No admin user found. Report not sent.")
