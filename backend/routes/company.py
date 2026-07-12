from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from extensions import db
from models.user import User
from models.company import Company
from models.job_position import JobPosition
from models.application import Application
from models.placement import Placement
from utils.decorators import company_required
from utils.cache import cache_delete, cache_delete_pattern
from datetime import datetime

company_bp = Blueprint('company', __name__)

@company_bp.route('/dashboard', methods=['GET'])
@company_required
def company_dashboard():
    """Company dashboard — company details, drives, application counts."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    company = user.company_profile
    
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404
    
    drives = JobPosition.query.filter_by(company_id=company.id).all()
    
    drive_data = []
    for drive in drives:
        app_count = Application.query.filter_by(job_position_id=drive.id).count()
        d = drive.to_dict()
        d['application_count'] = app_count
        drive_data.append(d)
    
    return jsonify({
        'company': company.to_dict(),
        'drives': drive_data,
        'total_drives': len(drives),
        'total_applications': sum(d['application_count'] for d in drive_data)
    }), 200


@company_bp.route('/profile', methods=['GET'])
@company_required
def get_profile():
    """Get company profile details."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    company = user.company_profile
    
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404
    
    return jsonify({
        'user': user.to_dict(),
        'profile': company.to_dict()
    }), 200


@company_bp.route('/profile', methods=['PUT'])
@company_required
def update_profile():
    """Update company profile details."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    company = user.company_profile
    
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404
    
    data = request.get_json()
    
    # Update fields if provided
    if 'company_name' in data:
        company.company_name = data['company_name']
    if 'industry' in data:
        company.industry = data['industry']
    if 'website' in data:
        company.website = data['website']
    if 'hr_contact' in data:
        company.hr_contact = data['hr_contact']
    if 'hr_email' in data:
        company.hr_email = data['hr_email']
    if 'description' in data:
        company.description = data['description']
    if 'address' in data:
        company.address = data['address']
    
    # Also update user email if provided
    if 'email' in data:
        user.email = data['email']
    
    db.session.commit()
    cache_delete_pattern('companies:*')
    
    return jsonify({
        'message': 'Profile updated successfully',
        'profile': company.to_dict()
    }), 200


@company_bp.route('/drives', methods=['GET'])
@company_required
def get_drives():
    """List all placement drives created by this company."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    company = user.company_profile
    
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404
    
    drives = JobPosition.query.filter_by(company_id=company.id).all()
    result = []
    for drive in drives:
        d = drive.to_dict()
        d['application_count'] = Application.query.filter_by(job_position_id=drive.id).count()
        result.append(d)
    
    return jsonify(result), 200


@company_bp.route('/drives', methods=['POST'])
@company_required
def create_drive():
    """Create a new placement drive. Company must be approved first."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    company = user.company_profile
    
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404
    
    # Check if company is approved
    if company.approval_status != 'approved':
        return jsonify({'error': 'Your company must be approved by admin before creating drives'}), 403
    
    data = request.get_json()
    
    # Validate required fields
    job_title = data.get('job_title', '').strip()
    if not job_title:
        return jsonify({'error': 'Job title is required'}), 400
    
    # Parse deadline
    deadline = None
    if data.get('application_deadline'):
        try:
            deadline = datetime.fromisoformat(data['application_deadline'])
        except ValueError:
            return jsonify({'error': 'Invalid deadline format. Use ISO format.'}), 400
    
    drive = JobPosition(
        company_id=company.id,
        job_title=job_title,
        job_description=data.get('job_description', ''),
        eligibility_branch=data.get('eligibility_branch', ''),
        eligibility_cgpa=data.get('eligibility_cgpa', 0.0),
        eligibility_year=data.get('eligibility_year'),
        salary_package=data.get('salary_package', ''),
        location=data.get('location', ''),
        drive_type=data.get('drive_type', 'On-campus'),
        application_deadline=deadline,
        status='pending'  # Needs admin approval
    )
    
    db.session.add(drive)
    db.session.commit()
    
    cache_delete('admin:dashboard')
    cache_delete_pattern('drives:*')
    
    return jsonify({
        'message': 'Drive created successfully. Waiting for admin approval.',
        'drive': drive.to_dict()
    }), 201


@company_bp.route('/drives/<int:drive_id>', methods=['PUT'])
@company_required
def update_drive(drive_id):
    """Update a placement drive (only if it belongs to this company)."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    company = user.company_profile
    
    drive = JobPosition.query.get(drive_id)
    if not drive or drive.company_id != company.id:
        return jsonify({'error': 'Drive not found'}), 404
    
    data = request.get_json()
    
    if 'job_title' in data:
        drive.job_title = data['job_title']
    if 'job_description' in data:
        drive.job_description = data['job_description']
    if 'eligibility_branch' in data:
        drive.eligibility_branch = data['eligibility_branch']
    if 'eligibility_cgpa' in data:
        drive.eligibility_cgpa = data['eligibility_cgpa']
    if 'eligibility_year' in data:
        drive.eligibility_year = data['eligibility_year']
    if 'salary_package' in data:
        drive.salary_package = data['salary_package']
    if 'location' in data:
        drive.location = data['location']
    if 'status' in data and data['status'] == 'closed':
        drive.status = 'closed'
    if 'application_deadline' in data:
        try:
            drive.application_deadline = datetime.fromisoformat(data['application_deadline'])
        except ValueError:
            pass
    
    db.session.commit()
    cache_delete_pattern('drives:*')
    
    return jsonify({'message': 'Drive updated', 'drive': drive.to_dict()}), 200


@company_bp.route('/drives/<int:drive_id>/applications', methods=['GET'])
@company_required
def get_drive_applications(drive_id):
    """View all applications for a specific drive."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    company = user.company_profile
    
    drive = JobPosition.query.get(drive_id)
    if not drive or drive.company_id != company.id:
        return jsonify({'error': 'Drive not found'}), 404
    
    applications = Application.query.filter_by(job_position_id=drive_id).all()
    result = []
    for app in applications:
        data = app.to_dict()
        # Include student details
        if app.student:
            data['student_roll'] = app.student.roll_number
            data['student_year'] = app.student.year
            data['student_skills'] = app.student.skills
            data['student_resume'] = app.student.resume_url
            data['student_email'] = app.student.user.email if app.student.user else None
        result.append(data)
    
    return jsonify({
        'drive': drive.to_dict(),
        'applications': result
    }), 200


@company_bp.route('/applications/<int:app_id>/status', methods=['PUT'])
@company_required
def update_application_status(app_id):
    """Update application status (schedule interview, shortlist, select, reject)."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    company = user.company_profile
    
    application = Application.query.get(app_id)
    if not application:
        return jsonify({'error': 'Application not found'}), 404
    
    # Verify this application belongs to one of the company's drives
    drive = JobPosition.query.get(application.job_position_id)
    if not drive or drive.company_id != company.id:
        return jsonify({'error': 'Not authorized to update this application'}), 403
    
    data = request.get_json()
    new_status = data.get('status')
    
    if new_status not in ['interview_scheduled', 'shortlisted', 'selected', 'rejected']:
        return jsonify({'error': 'Status must be interview_scheduled, shortlisted, selected, or rejected'}), 400
    
    application.status = new_status
    
    # Update optional fields
    if 'remarks' in data:
        application.remarks = data['remarks']
    if 'interview_notes' in data:
        application.interview_notes = data['interview_notes']
    
    # Handle interview scheduling
    if new_status == 'interview_scheduled':
        if 'interview_date' in data and data['interview_date']:
            try:
                application.interview_date = datetime.fromisoformat(data['interview_date'])
            except ValueError:
                return jsonify({'error': 'Invalid interview date format'}), 400
        if 'interview_mode' in data:
            application.interview_mode = data['interview_mode']
        if 'interview_link' in data:
            application.interview_link = data['interview_link']
    
    # If selected, create a Placement record
    if new_status == 'selected':
        existing = Placement.query.filter_by(
            student_id=application.student_id,
            job_position_id=application.job_position_id
        ).first()
        if not existing:
            placement = Placement(
                student_id=application.student_id,
                job_position_id=application.job_position_id,
                company_id=company.id,
                salary_package=drive.salary_package
            )
            db.session.add(placement)
    
    db.session.commit()
    cache_delete('admin:dashboard')
    
    return jsonify({
        'message': f'Application {new_status} successfully',
        'application': application.to_dict()
    }), 200
