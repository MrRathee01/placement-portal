from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from extensions import db
from models.user import User
from models.company import Company
from models.student import Student
from models.job_position import JobPosition
from models.application import Application
from models.placement import Placement
from utils.decorators import admin_required
from utils.cache import cache_get, cache_set, cache_delete, cache_delete_pattern

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def admin_dashboard():
    """Admin dashboard — shows overall stats."""
    # Try cache first
    cached = cache_get('admin:dashboard')
    if cached:
        return jsonify(cached), 200
    
    stats = {
        'total_students': Student.query.count(),
        'total_companies': Company.query.count(),
        'total_drives': JobPosition.query.count(),
        'total_applications': Application.query.count(),
        'pending_companies': Company.query.filter_by(approval_status='pending').count(),
        'pending_drives': JobPosition.query.filter_by(status='pending').count(),
        'total_placements': Placement.query.count(),
        'approved_companies': Company.query.filter_by(approval_status='approved').count(),
        'approved_drives': JobPosition.query.filter_by(status='approved').count(),
    }
    
    cache_set('admin:dashboard', stats, ttl=60)
    return jsonify(stats), 200


@admin_bp.route('/companies', methods=['GET'])
@admin_required
def get_all_companies():
    """List all registered companies."""
    status_filter = request.args.get('status')  # pending, approved, rejected
    
    query = Company.query
    if status_filter:
        query = query.filter_by(approval_status=status_filter)
    
    companies = query.all()
    result = []
    for c in companies:
        data = c.to_dict()
        data['username'] = c.user.username if c.user else None
        data['email'] = c.user.email if c.user else None
        data['is_active'] = c.user.is_active if c.user else None
        result.append(data)
    
    return jsonify(result), 200


@admin_bp.route('/companies/<int:company_id>/approve', methods=['PUT'])
@admin_required
def approve_company(company_id):
    """Approve or reject a company registration."""
    company = Company.query.get(company_id)
    if not company:
        return jsonify({'error': 'Company not found'}), 404
    
    data = request.get_json()
    new_status = data.get('status')  # approved or rejected
    
    if new_status not in ['approved', 'rejected']:
        return jsonify({'error': 'Status must be approved or rejected'}), 400
    
    company.approval_status = new_status
    db.session.commit()
    
    # Invalidate caches
    cache_delete('admin:dashboard')
    cache_delete_pattern('companies:*')
    
    return jsonify({'message': f'Company {new_status} successfully', 'company': company.to_dict()}), 200


@admin_bp.route('/drives', methods=['GET'])
@admin_required
def get_all_drives():
    """List all placement drives."""
    status_filter = request.args.get('status')
    
    query = JobPosition.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    drives = query.all()
    result = [d.to_dict() for d in drives]
    return jsonify(result), 200


@admin_bp.route('/drives/<int:drive_id>/approve', methods=['PUT'])
@admin_required
def approve_drive(drive_id):
    """Approve or reject a placement drive."""
    drive = JobPosition.query.get(drive_id)
    if not drive:
        return jsonify({'error': 'Drive not found'}), 404
    
    data = request.get_json()
    new_status = data.get('status')  # approved, rejected, or closed
    
    if new_status not in ['approved', 'rejected', 'closed']:
        return jsonify({'error': 'Status must be approved, rejected, or closed'}), 400
    
    drive.status = new_status
    db.session.commit()
    
    cache_delete('admin:dashboard')
    cache_delete_pattern('drives:*')
    
    return jsonify({'message': f'Drive {new_status} successfully', 'drive': drive.to_dict()}), 200


@admin_bp.route('/students', methods=['GET'])
@admin_required
def get_all_students():
    """List all registered students."""
    students = Student.query.all()
    result = []
    for s in students:
        data = s.to_dict()
        data['username'] = s.user.username if s.user else None
        data['email'] = s.user.email if s.user else None
        data['is_active'] = s.user.is_active if s.user else None
        result.append(data)
    return jsonify(result), 200


@admin_bp.route('/applications', methods=['GET'])
@admin_required
def get_all_applications():
    """List all student applications."""
    applications = Application.query.all()
    result = [a.to_dict() for a in applications]
    return jsonify(result), 200


@admin_bp.route('/users/<int:user_id>/toggle-active', methods=['PUT'])
@admin_required
def toggle_user_active(user_id):
    """Activate or deactivate a user (blacklist)."""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if user.role == 'admin':
        return jsonify({'error': 'Cannot deactivate admin'}), 400
    
    data = request.get_json()
    
    # Toggle is_active on User
    if 'is_active' in data:
        user.is_active = data['is_active']
    
    # Toggle blacklist on profile
    if 'is_blacklisted' in data:
        if user.role == 'company' and user.company_profile:
            user.company_profile.is_blacklisted = data['is_blacklisted']
            # If blacklisted, also close all their pending/approved drives
            if data['is_blacklisted']:
                for drive in user.company_profile.job_positions:
                    if drive.status in ['pending', 'approved']:
                        drive.status = 'closed'
        elif user.role == 'student' and user.student_profile:
            user.student_profile.is_blacklisted = data['is_blacklisted']
    
    db.session.commit()
    cache_delete('admin:dashboard')
    
    return jsonify({'message': 'User updated successfully', 'user': user.to_dict()}), 200


@admin_bp.route('/search', methods=['GET'])
@admin_required
def search():
    """Search companies and students by name."""
    query = request.args.get('q', '').strip()
    search_type = request.args.get('type', 'all')  # all, students, companies
    
    if not query:
        return jsonify({'error': 'Search query is required'}), 400
    
    results = {'students': [], 'companies': []}
    
    if search_type in ['all', 'students']:
        students = Student.query.filter(
            Student.full_name.ilike(f'%{query}%')
        ).all()
        results['students'] = [s.to_dict() for s in students]
    
    if search_type in ['all', 'companies']:
        companies = Company.query.filter(
            Company.company_name.ilike(f'%{query}%')
        ).all()
        results['companies'] = [c.to_dict() for c in companies]
    
    return jsonify(results), 200


# ─── Viva Demo: Trigger Celery Tasks ─────────────────────────

@admin_bp.route('/trigger-reminders', methods=['POST'])
@admin_required
def trigger_reminders():
    """Manually trigger daily reminder emails (for viva demo)."""
    try:
        from app import celery
        if celery:
            celery.send_task('tasks.send_daily_reminders')
            return jsonify({'message': 'Daily reminders triggered successfully'}), 200
        else:
            return jsonify({'error': 'Celery is not available'}), 503
    except Exception as e:
        return jsonify({'error': f'Failed to trigger reminders: {str(e)}'}), 500


@admin_bp.route('/trigger-reports', methods=['POST'])
@admin_required
def trigger_reports():
    """Manually trigger monthly report generation (for viva demo)."""
    try:
        from app import celery
        if celery:
            celery.send_task('tasks.send_monthly_report')
            return jsonify({'message': 'Monthly report triggered successfully'}), 200
        else:
            return jsonify({'error': 'Celery is not available'}), 503
    except Exception as e:
        return jsonify({'error': f'Failed to trigger report: {str(e)}'}), 500
