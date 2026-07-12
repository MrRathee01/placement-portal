from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from extensions import db
from models.user import User
from models.student import Student
from models.job_position import JobPosition
from models.application import Application
from models.placement import Placement
from utils.decorators import student_required
from utils.cache import cache_get, cache_set, cache_delete
from datetime import datetime
import os

student_bp = Blueprint('student', __name__)

@student_bp.route('/dashboard', methods=['GET'])
@student_required
def student_dashboard():
    """Student dashboard — approved drives, applied count, placements."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    student = user.student_profile
    
    if not student:
        return jsonify({'error': 'Student profile not found'}), 404
    
    # Get approved drives (not closed, deadline not passed)
    approved_drives = JobPosition.query.filter_by(status='approved').all()
    
    # Student's applications
    my_applications = Application.query.filter_by(student_id=student.id).all()
    
    # Student's placements
    my_placements = Placement.query.filter_by(student_id=student.id).all()
    
    return jsonify({
        'student': student.to_dict(),
        'approved_drives': [d.to_dict() for d in approved_drives],
        'total_applications': len(my_applications),
        'total_placements': len(my_placements)
    }), 200


@student_bp.route('/profile', methods=['GET'])
@student_required
def get_profile():
    """Get student profile details."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    student = user.student_profile
    
    if not student:
        return jsonify({'error': 'Student profile not found'}), 404
    
    return jsonify({
        'user': user.to_dict(),
        'profile': student.to_dict()
    }), 200


@student_bp.route('/profile', methods=['PUT'])
@student_required
def update_profile():
    """Update student profile details."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    student = user.student_profile
    
    if not student:
        return jsonify({'error': 'Student profile not found'}), 404
    
    data = request.get_json()
    
    if 'full_name' in data:
        student.full_name = data['full_name']
    if 'roll_number' in data:
        student.roll_number = data['roll_number']
    if 'branch' in data:
        student.branch = data['branch']
    if 'year' in data:
        student.year = data['year']
    if 'cgpa' in data:
        student.cgpa = data['cgpa']
    if 'phone' in data:
        student.phone = data['phone']
    if 'resume_url' in data:
        student.resume_url = data['resume_url']
    if 'skills' in data:
        student.skills = data['skills']
    if 'email' in data:
        user.email = data['email']
    
    db.session.commit()
    
    return jsonify({
        'message': 'Profile updated successfully',
        'profile': student.to_dict()
    }), 200


@student_bp.route('/resume', methods=['POST'])
@student_required
def upload_resume():
    """Upload resume as PDF file."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    student = user.student_profile
    
    if not student:
        return jsonify({'error': 'Student profile not found'}), 404
    
    if 'resume' not in request.files:
        return jsonify({'error': 'No file uploaded. Use form field name "resume".'}), 400
    
    file = request.files['resume']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Validate PDF
    if not file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Only PDF files are allowed'}), 400
    
    # Save file with unique name: resume_<student_id>_<roll>.pdf
    from config import Config
    roll = student.roll_number or str(student.id)
    filename = f"resume_{student.id}_{roll}.pdf"
    filepath = os.path.join(Config.UPLOAD_DIR, filename)
    file.save(filepath)
    
    # Update student record with the URL
    student.resume_url = f"/uploads/{filename}"
    db.session.commit()
    
    return jsonify({
        'message': 'Resume uploaded successfully',
        'resume_url': student.resume_url,
        'profile': student.to_dict()
    }), 200


@student_bp.route('/drives', methods=['GET'])
@student_required
def get_approved_drives():
    """List all approved drives with optional eligibility filtering."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    student = user.student_profile
    
    # Get filter params
    branch_filter = request.args.get('branch')
    search_query = request.args.get('q', '').strip()
    
    # Get all approved drives
    query = JobPosition.query.filter_by(status='approved')
    
    # Apply search
    if search_query:
        query = query.filter(
            db.or_(
                JobPosition.job_title.ilike(f'%{search_query}%'),
                JobPosition.job_description.ilike(f'%{search_query}%')
            )
        )
    
    drives = query.all()
    
    # Filter by eligibility if student profile exists
    result = []
    for drive in drives:
        d = drive.to_dict()
        
        # Check if student already applied
        if student:
            existing_app = Application.query.filter_by(
                student_id=student.id,
                job_position_id=drive.id
            ).first()
            d['already_applied'] = existing_app is not None
            d['application_status'] = existing_app.status if existing_app else None
            
            # Check eligibility
            eligible = True
            if drive.eligibility_cgpa and student.cgpa and student.cgpa < drive.eligibility_cgpa:
                eligible = False
            if drive.eligibility_year and student.year and student.year != drive.eligibility_year:
                eligible = False
            if drive.eligibility_branch and student.branch:
                allowed_branches = [b.strip().lower() for b in drive.eligibility_branch.split(',')]
                if 'all' not in allowed_branches and student.branch.lower() not in allowed_branches:
                    eligible = False
            d['is_eligible'] = eligible
        else:
            d['already_applied'] = False
            d['is_eligible'] = True
        
        result.append(d)
    
    return jsonify(result), 200


@student_bp.route('/drives/<int:drive_id>/apply', methods=['POST'])
@student_required
def apply_for_drive(drive_id):
    """Apply for a placement drive."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    student = user.student_profile
    
    if not student:
        return jsonify({'error': 'Student profile not found'}), 404
    
    drive = JobPosition.query.get(drive_id)
    if not drive:
        return jsonify({'error': 'Drive not found'}), 404
    
    if drive.status != 'approved':
        return jsonify({'error': 'This drive is not accepting applications'}), 400
    
    # Check deadline
    if drive.application_deadline and drive.application_deadline < datetime.utcnow():
        return jsonify({'error': 'Application deadline has passed'}), 400
    
    # Check if already applied (extra safety — DB constraint also prevents this)
    existing = Application.query.filter_by(
        student_id=student.id,
        job_position_id=drive_id
    ).first()
    if existing:
        return jsonify({'error': 'You have already applied for this drive'}), 409
    
    # Check eligibility
    if drive.eligibility_cgpa and student.cgpa and student.cgpa < drive.eligibility_cgpa:
        return jsonify({'error': f'Minimum CGPA required: {drive.eligibility_cgpa}. Your CGPA: {student.cgpa}'}), 400
    
    if drive.eligibility_year and student.year and student.year != drive.eligibility_year:
        return jsonify({'error': f'This drive is for {drive.eligibility_year} batch students only'}), 400
    
    # Create application
    application = Application(
        student_id=student.id,
        job_position_id=drive_id,
        status='applied'
    )
    
    db.session.add(application)
    db.session.commit()
    
    cache_delete('admin:dashboard')
    
    return jsonify({
        'message': 'Application submitted successfully',
        'application': application.to_dict()
    }), 201


@student_bp.route('/applications', methods=['GET'])
@student_required
def get_my_applications():
    """View all applications by the current student."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    student = user.student_profile
    
    if not student:
        return jsonify({'error': 'Student profile not found'}), 404
    
    applications = Application.query.filter_by(student_id=student.id).all()
    result = [a.to_dict() for a in applications]
    
    return jsonify(result), 200


@student_bp.route('/history', methods=['GET'])
@student_required
def get_placement_history():
    """View placement history (selected positions)."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    student = user.student_profile
    
    if not student:
        return jsonify({'error': 'Student profile not found'}), 404
    
    placements = Placement.query.filter_by(student_id=student.id).all()
    result = [p.to_dict() for p in placements]
    
    return jsonify(result), 200
