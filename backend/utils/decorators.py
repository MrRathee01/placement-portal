from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from models.user import User

def role_required(required_role):
    """Decorator to restrict access to users with a specific role."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            if not user:
                return jsonify({'error': 'User not found'}), 404
            if not user.is_active:
                return jsonify({'error': 'Account is deactivated'}), 403
            if user.role != required_role:
                return jsonify({'error': f'Access denied. {required_role} role required.'}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator

def admin_required(fn):
    """Shortcut decorator for admin-only endpoints."""
    return role_required('admin')(fn)

def company_required(fn):
    """Shortcut decorator for company-only endpoints."""
    return role_required('company')(fn)

def student_required(fn):
    """Shortcut decorator for student-only endpoints."""
    return role_required('student')(fn)
