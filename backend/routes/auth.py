from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from extensions import db, cache
from models.user import User
from models.company import Company
from models.student import Student
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new student or company user."""
    data = request.get_json()
    
    # Validate required fields
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '').strip()
    role = data.get('role', '').strip()
    
    if not username or not email or not password or not role:
        return jsonify({'error': 'All fields are required (username, email, password, role)'}), 400
    
    if role not in ['student', 'company']:
        return jsonify({'error': 'Role must be student or company'}), 400
    
    # Check if username or email already exists
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username already exists'}), 409
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already exists'}), 409
    
    # Create User
    user = User(username=username, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.flush()  # Get user.id before creating profile
    
    # Create role-specific profile
    profile = None
    if role == 'student':
        full_name = data.get('full_name', username)
        profile = Student(
            user_id=user.id,
            full_name=full_name,
            roll_number=data.get('roll_number'),
            branch=data.get('branch'),
            year=data.get('year'),
            cgpa=data.get('cgpa')
        )
        db.session.add(profile)
    elif role == 'company':
        company_name = data.get('company_name', username)
        profile = Company(
            user_id=user.id,
            company_name=company_name,
            industry=data.get('industry'),
            website=data.get('website'),
            hr_contact=data.get('hr_contact'),
            hr_email=data.get('hr_email', email),
            description=data.get('description')
        )
        db.session.add(profile)
    
    db.session.commit()
    
    # Create JWT token
    token = create_access_token(identity=str(user.id))
    
    return jsonify({
        'message': 'Registration successful',
        'token': token,
        'user': user.to_dict(),
        'profile': profile.to_dict() if profile else None
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    """Login for admin, company, or student users."""
    data = request.get_json()
    
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    
    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400
    
    # Find user
    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid username or password'}), 401
    
    # Check if active
    if not user.is_active:
        return jsonify({'error': 'Your account has been deactivated. Contact admin.'}), 403
    
    # Check if blacklisted (for company or student)
    if user.role == 'company' and user.company_profile and user.company_profile.is_blacklisted:
        return jsonify({'error': 'Your company has been blacklisted. Contact admin.'}), 403
    if user.role == 'student' and user.student_profile and user.student_profile.is_blacklisted:
        return jsonify({'error': 'Your account has been blacklisted. Contact admin.'}), 403
    
    # Create JWT token
    token = create_access_token(identity=str(user.id))
    
    # Build profile data
    profile = None
    if user.role == 'company' and user.company_profile:
        profile = user.company_profile.to_dict()
    elif user.role == 'student' and user.student_profile:
        profile = user.student_profile.to_dict()
    
    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user': user.to_dict(),
        'profile': profile
    }), 200


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get the currently authenticated user's info."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    profile = None
    if user.role == 'company' and user.company_profile:
        profile = user.company_profile.to_dict()
    elif user.role == 'student' and user.student_profile:
        profile = user.student_profile.to_dict()
    
    return jsonify({
        'user': user.to_dict(),
        'profile': profile
    }), 200


@auth_bp.route('/time', methods=['GET'])
@cache.cached(timeout=30)
def get_cached_time():
    """Cached time endpoint — for viva demo of Redis caching."""
    return jsonify({
        'time': datetime.utcnow().isoformat(),
        'message': 'This response is cached for 30 seconds'
    }), 200
