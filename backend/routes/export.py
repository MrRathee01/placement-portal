import io
import csv
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import get_jwt_identity
from extensions import db
from models.user import User
from models.application import Application
from utils.decorators import student_required

export_bp = Blueprint('export', __name__)

@export_bp.route('/csv', methods=['GET'])
@student_required
def export_csv():
    """Synchronous CSV download — direct file response."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    student = user.student_profile
    
    if not student:
        return jsonify({'error': 'Student profile not found'}), 404
    
    # Get all applications for this student
    applications = Application.query.filter_by(student_id=student.id).all()
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow(['Student ID', 'Student Name', 'Company Name', 'Drive Title', 'Application Status', 'Application Date', 'Remarks'])
    
    # Data rows
    for app in applications:
        writer.writerow([
            student.roll_number or student.id,
            student.full_name,
            app.job_position.company.company_name if app.job_position and app.job_position.company else 'N/A',
            app.job_position.job_title if app.job_position else 'N/A',
            app.status,
            app.application_date.strftime('%Y-%m-%d') if app.application_date else 'N/A',
            app.remarks or ''
        ])
    
    # Send as file
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'applications_{student.roll_number or student.id}.csv'
    )


@export_bp.route('/csv/async', methods=['POST'])
@student_required
def export_csv_async():
    """Async CSV export via Celery — sends email when done."""
    user_id = get_jwt_identity()
    try:
        from app import celery
        if celery:
            task = celery.send_task('tasks.generate_csv_export', args=[user_id])
            return jsonify({
                'message': 'Export started. You will receive an email when it is ready.',
                'task_id': task.id
            }), 202
        else:
            return jsonify({'error': 'Celery is not available. Use the sync export instead.'}), 503
    except Exception as e:
        return jsonify({'error': f'Celery not available: {str(e)}. Use sync export.'}), 503
