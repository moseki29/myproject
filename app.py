"""
Study Assistant App - Main Flask Application
A study management system that weights modules by difficulty and personalizes timetables
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime, timedelta
import jwt
from functools import wraps

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///study_assistant.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET'] = os.environ.get('JWT_SECRET', 'jwt-secret-key-change-in-production')

# Serve offline manager script
@app.route('/static/offline_manager.js')
def serve_offline_manager():
    """Serve offline manager JavaScript file"""
    try:
        with open('offline_manager.js', 'r', encoding='utf-8') as f:
            return app.response_class(
                response=f.read(),
                status=200,
                mimetype='application/javascript'
            )
    except FileNotFoundError:
        return jsonify({'error': 'offline_manager.js not found'}), 404

# Serve service worker script
@app.route('/static/service_worker.js')
def serve_service_worker():
    """Serve service worker JavaScript file"""
    try:
        with open('static_service_worker.js', 'r', encoding='utf-8') as f:
            return app.response_class(
                response=f.read(),
                status=200,
                mimetype='application/javascript'
            )
    except FileNotFoundError:
        return jsonify({'error': 'service_worker.js not found'}), 404

# Initialize database
db = SQLAlchemy(app)

# ============================================================================
# DATABASE MODELS
# ============================================================================

class User(db.Model):
    """User model for authentication and profile"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    student_type = db.Column(db.String(50), nullable=False)  # Gamer, Visual, Auditory, Kinesthetic, Balanced
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    modules = db.relationship('Module', backref='owner', lazy=True, cascade='all, delete-orphan')
    study_sessions = db.relationship('StudySession', backref='user', lazy=True, cascade='all, delete-orphan')
    timetables = db.relationship('Timetable', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'student_type': self.student_type,
            'created_at': self.created_at.isoformat(),
            'is_admin': self.is_admin
        }


class Module(db.Model):
    """Module/Subject model"""
    __tablename__ = 'modules'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    name = db.Column(db.String(200), nullable=False)
    code = db.Column(db.String(20), nullable=False)
    credits = db.Column(db.Integer, nullable=False)
    difficulty = db.Column(db.Integer, nullable=False)  # 1-5 scale
    challenge = db.Column(db.Integer, nullable=False)   # 1-5 scale
    target_grade = db.Column(db.String(10), nullable=True)  # A, B, C, etc.
    color = db.Column(db.String(7), default='#3498db')   # Hex color for UI
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    study_sessions = db.relationship('StudySession', backref='module', lazy=True, cascade='all, delete-orphan')
    timetables = db.relationship('Timetable', backref='module', lazy=True, cascade='all, delete-orphan')
    
    def calculate_priority(self):
        """Calculate study priority based on difficulty and challenge (1-10 scale)"""
        return ((self.difficulty + self.challenge) / 2) * 2
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'credits': self.credits,
            'difficulty': self.difficulty,
            'challenge': self.challenge,
            'target_grade': self.target_grade,
            'color': self.color,
            'priority': self.calculate_priority(),
            'created_at': self.created_at.isoformat()
        }


class StudySession(db.Model):
    """Study session tracker"""
    __tablename__ = 'study_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    module_id = db.Column(db.Integer, db.ForeignKey('modules.id'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    duration_mins = db.Column(db.Integer, nullable=False)  # Study duration in minutes
    study_method = db.Column(db.String(50), nullable=False)  # Revision, Practice Questions, Notes, Active Recall, Spaced Repetition
    effectiveness = db.Column(db.Integer, nullable=False)  # 1-5 rating
    notes = db.Column(db.Text, nullable=True)
    topics_covered = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'module_id': self.module_id,
            'module_name': self.module.name,
            'date': self.date.isoformat(),
            'duration_mins': self.duration_mins,
            'study_method': self.study_method,
            'effectiveness': self.effectiveness,
            'notes': self.notes,
            'topics_covered': self.topics_covered,
            'created_at': self.created_at.isoformat()
        }


class Timetable(db.Model):
    """Personalized study timetable"""
    __tablename__ = 'timetables'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    module_id = db.Column(db.Integer, db.ForeignKey('modules.id'), nullable=False, index=True)
    day_of_week = db.Column(db.Integer, nullable=False)  # 0-6 (Monday-Sunday)
    start_time = db.Column(db.String(5), nullable=False)  # HH:MM format
    end_time = db.Column(db.String(5), nullable=False)
    study_method = db.Column(db.String(50), nullable=False)
    priority = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        return {
            'id': self.id,
            'module_id': self.module_id,
            'module_name': self.module.name,
            'day_of_week': self.day_of_week,
            'day_name': days[self.day_of_week],
            'start_time': self.start_time,
            'end_time': self.end_time,
            'study_method': self.study_method,
            'priority': self.priority,
            'created_at': self.created_at.isoformat()
        }


class AdminLog(db.Model):
    """Admin action logging"""
    __tablename__ = 'admin_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(100), nullable=False)
    target_user_id = db.Column(db.Integer, nullable=True)
    details = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    admin = db.relationship('User', backref='admin_logs')
    
    def to_dict(self):
        return {
            'id': self.id,
            'admin_id': self.admin_id,
            'action': self.action,
            'target_user_id': self.target_user_id,
            'details': self.details,
            'timestamp': self.timestamp.isoformat()
        }


# ============================================================================
# AUTHENTICATION DECORATORS
# ============================================================================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        if not user or not user.is_admin:
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function


# ============================================================================
# ROUTES - AUTHENTICATION
# ============================================================================

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        # Validate input
        if not data.get('email') or not data.get('password') or not data.get('name'):
            return jsonify({'error': 'Email, password, and name are required'}), 400
        
        # Check if user exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        # Create new user
        user = User(
            email=data['email'],
            name=data['name'],
            student_type=data.get('student_type', 'Balanced')
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        session['user_id'] = user.id
        
        if request.is_json:
            return jsonify({'message': 'Signup successful', 'user': user.to_dict()}), 201
        return redirect(url_for('setup_modules'))
    
    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        user = User.query.filter_by(email=data.get('email')).first()
        
        if not user or not user.check_password(data.get('password', '')):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        session['user_id'] = user.id
        
        if request.is_json:
            return jsonify({'message': 'Login successful', 'user': user.to_dict()}), 200
        return redirect(url_for('dashboard'))
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('login'))


# ============================================================================
# ROUTES - MODULE MANAGEMENT
# ============================================================================

@app.route('/setup-modules', methods=['GET', 'POST'])
@login_required
def setup_modules():
    """Setup/add modules for the first time"""
    if request.method == 'POST':
        user_id = session['user_id']
        data = request.get_json() if request.is_json else request.form
        
        module = Module(
            user_id=user_id,
            name=data.get('name'),
            code=data.get('code'),
            credits=int(data.get('credits', 1)),
            difficulty=int(data.get('difficulty', 3)),
            challenge=int(data.get('challenge', 3)),
            target_grade=data.get('target_grade'),
            color=data.get('color', '#3498db')
        )
        
        db.session.add(module)
        db.session.commit()
        
        if request.is_json:
            return jsonify({'message': 'Module added', 'module': module.to_dict()}), 201
        return redirect(url_for('dashboard'))
    
    return render_template('setup_modules.html')


@app.route('/modules', methods=['GET'])
@login_required
def get_modules():
    """Get all modules for current user"""
    user_id = session['user_id']
    modules = Module.query.filter_by(user_id=user_id).all()
    return jsonify([m.to_dict() for m in modules])


@app.route('/module/<int:module_id>', methods=['GET', 'PUT', 'DELETE'])
@login_required
def manage_module(module_id):
    """Get, update, or delete a specific module"""
    user_id = session['user_id']
    module = Module.query.filter_by(id=module_id, user_id=user_id).first_or_404()
    
    if request.method == 'GET':
        return jsonify(module.to_dict())
    
    elif request.method == 'PUT':
        data = request.get_json()
        module.name = data.get('name', module.name)
        module.code = data.get('code', module.code)
        module.credits = data.get('credits', module.credits)
        module.difficulty = data.get('difficulty', module.difficulty)
        module.challenge = data.get('challenge', module.challenge)
        module.target_grade = data.get('target_grade', module.target_grade)
        module.color = data.get('color', module.color)
        module.updated_at = datetime.utcnow()
        
        db.session.commit()
        return jsonify({'message': 'Module updated', 'module': module.to_dict()})
    
    elif request.method == 'DELETE':
        db.session.delete(module)
        db.session.commit()
        return jsonify({'message': 'Module deleted'}), 204


# ============================================================================
# TIMETABLE GENERATION ALGORITHM
# ============================================================================

def generate_timetable_for_user(user_id):
    """Generate a personalized timetable for the user"""
    user = User.query.get(user_id)
    modules = Module.query.filter_by(user_id=user_id).all()
    
    if not modules:
        return []
    
    # Delete existing timetable entries
    Timetable.query.filter_by(user_id=user_id).delete()
    db.session.commit()
    
    # Calculate priority for each module
    module_priorities = []
    for module in modules:
        priority = module.calculate_priority()
        module_priorities.append((module, priority))
    
    # Sort by priority (highest first)
    module_priorities.sort(key=lambda x: x[1], reverse=True)
    
    # Define study methods based on learning style
    study_methods = {
        'Gamer': ['Practice Questions', 'Active Recall', 'Practice Questions', 'Active Recall', 'Spaced Repetition'],
        'Visual': ['Note-taking', 'Note-taking', 'Revision', 'Active Recall', 'Spaced Repetition'],
        'Auditory': ['Group Study', 'Note-taking', 'Active Recall', 'Revision', 'Note-taking'],
        'Kinesthetic': ['Practice Questions', 'Active Recall', 'Practice Questions', 'Spaced Repetition', 'Note-taking'],
        'Balanced': ['Revision', 'Practice Questions', 'Active Recall', 'Note-taking', 'Spaced Repetition']
    }
    
    student_methods = study_methods.get(user.student_type, study_methods['Balanced'])
    
    # Time slots definition
    time_slots = [
        ('09:00', '11:00'),  # Morning - 2 hours
        ('11:30', '13:30'),  # Late morning - 2 hours
        ('14:00', '16:00'),  # Afternoon - 2 hours
        ('16:30', '18:30'),  # Late afternoon - 2 hours
        ('19:00', '21:00')   # Evening - 2 hours
    ]
    
    # Days of the week
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    # Gamer learning style: more frequent short sessions
    if user.student_type == 'Gamer':
        time_slots = [
            ('09:00', '10:30'),
            ('10:45', '12:15'),
            ('13:00', '14:30'),
            ('14:45', '16:15'),
            ('17:00', '18:30'),
            ('19:00', '20:30')
        ]
    
    # Allocate study sessions
    timetable_entries = []
    method_index = 0
    slot_index = 0
    
    # First pass: allocate high-priority modules
    for module, priority in module_priorities:
        study_sessions_per_week = max(2, int(priority / 2.5))
        
        for session_num in range(study_sessions_per_week):
            day_index = (len(timetable_entries) // 2) % 7
            slot_offset = (session_num + (len(timetable_entries) // 10)) % len(time_slots)
            
            start_time, end_time = time_slots[slot_offset]
            study_method = student_methods[method_index % len(student_methods)]
            method_index += 1
            
            entry = Timetable(
                user_id=user_id,
                module_id=module.id,
                day_of_week=day_index,
                start_time=start_time,
                end_time=end_time,
                study_method=study_method,
                priority=int(priority)
            )
            
            timetable_entries.append(entry)
            db.session.add(entry)
    
    db.session.commit()
    return [e.to_dict() for e in timetable_entries]


# ============================================================================
# ROUTES - STUDY SESSIONS
# ============================================================================

@app.route('/study-session', methods=['POST'])
@login_required
def log_study_session():
    """Log a study session"""
    user_id = session['user_id']
    data = request.get_json()
    
    session_obj = StudySession(
        user_id=user_id,
        module_id=data.get('module_id'),
        date=datetime.fromisoformat(data.get('date', datetime.now().isoformat())).date(),
        duration_mins=int(data.get('duration_mins', 0)),
        study_method=data.get('study_method'),
        effectiveness=int(data.get('effectiveness', 3)),
        notes=data.get('notes'),
        topics_covered=data.get('topics_covered')
    )
    
    db.session.add(session_obj)
    db.session.commit()
    
    return jsonify({'message': 'Study session logged', 'session': session_obj.to_dict()}), 201


@app.route('/study-sessions', methods=['GET'])
@login_required
def get_study_sessions():
    """Get study sessions for current user with optional filtering"""
    user_id = session['user_id']
    module_id = request.args.get('module_id')
    days_back = request.args.get('days', 30, type=int)
    
    query = StudySession.query.filter_by(user_id=user_id)
    
    if module_id:
        query = query.filter_by(module_id=module_id)
    
    since_date = datetime.now() - timedelta(days=days_back)
    query = query.filter(StudySession.date >= since_date.date())
    
    sessions = query.order_by(StudySession.date.desc()).all()
    return jsonify([s.to_dict() for s in sessions])


@app.route('/sync-sessions', methods=['POST'])
@login_required
def sync_sessions():
    """Batch upload study sessions from offline queue"""
    user_id = session['user_id']
    data = request.get_json()
    sessions_data = data.get('sessions', [])
    
    synced_ids = []
    failed_ids = []
    
    try:
        for idx, session_data in enumerate(sessions_data):
            try:
                # Create study session from offline data
                session_obj = StudySession(
                    user_id=user_id,
                    module_id=session_data.get('module_id'),
                    date=datetime.fromisoformat(session_data.get('date', datetime.now().isoformat())).date(),
                    duration_mins=int(session_data.get('duration_mins', 0)),
                    study_method=session_data.get('study_method'),
                    effectiveness=int(session_data.get('effectiveness', 3)),
                    notes=session_data.get('notes'),
                    topics_covered=session_data.get('topics_covered')
                )
                
                db.session.add(session_obj)
                db.session.commit()
                
                # Use index as ID reference for client-side tracking
                synced_ids.append(idx)
                
            except Exception as e:
                print(f'Error syncing session {idx}:', str(e))
                failed_ids.append(idx)
                db.session.rollback()
        
        return jsonify({
            'message': f'Sync complete: {len(synced_ids)} sessions synced, {len(failed_ids)} failed',
            'synced_ids': synced_ids,
            'failed_ids': failed_ids,
            'total': len(sessions_data)
        }), 200
        
    except Exception as e:
        print('Sync error:', str(e))
        db.session.rollback()
        return jsonify({'error': 'Sync failed: ' + str(e)}), 500


# ============================================================================
# ROUTES - TIMETABLE MANAGEMENT
# ============================================================================

@app.route('/timetable', methods=['GET'])
@login_required
def get_timetable():
    """Get user's current timetable"""
    user_id = session['user_id']
    timetable = Timetable.query.filter_by(user_id=user_id).all()
    
    # Group by day of week
    timetable_by_day = {}
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    for entry in timetable:
        day_name = days[entry.day_of_week]
        if day_name not in timetable_by_day:
            timetable_by_day[day_name] = []
        timetable_by_day[day_name].append(entry.to_dict())
    
    # Sort by start time
    for day in timetable_by_day:
        timetable_by_day[day].sort(key=lambda x: x['start_time'])
    
    return jsonify(timetable_by_day)


@app.route('/generate-timetable', methods=['POST'])
@login_required
def generate_timetable():
    """Auto-generate personalized timetable based on modules"""
    user_id = session['user_id']
    
    try:
        timetable = generate_timetable_for_user(user_id)
        return jsonify({
            'message': 'Timetable generated successfully',
            'timetable': timetable
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/timetable/<int:timetable_id>', methods=['PUT', 'DELETE'])
@login_required
def manage_timetable(timetable_id):
    """Update or delete a timetable entry"""
    user_id = session['user_id']
    entry = Timetable.query.filter_by(id=timetable_id, user_id=user_id).first_or_404()
    
    if request.method == 'PUT':
        data = request.get_json()
        entry.day_of_week = data.get('day_of_week', entry.day_of_week)
        entry.start_time = data.get('start_time', entry.start_time)
        entry.end_time = data.get('end_time', entry.end_time)
        entry.study_method = data.get('study_method', entry.study_method)
        entry.priority = data.get('priority', entry.priority)
        
        db.session.commit()
        return jsonify({'message': 'Timetable entry updated', 'entry': entry.to_dict()})
    
    elif request.method == 'DELETE':
        db.session.delete(entry)
        db.session.commit()
        return jsonify({'message': 'Timetable entry deleted'}), 204


# ============================================================================
# ROUTES - DASHBOARD & ANALYTICS
# ============================================================================

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    user_id = session['user_id']
    user = User.query.get(user_id)
    modules = Module.query.filter_by(user_id=user_id).all()
    
    return render_template('dashboard.html', user=user, modules=modules)


@app.route('/api/analytics', methods=['GET'])
@login_required
def get_analytics():
    """Get analytics data for dashboard"""
    user_id = session['user_id']
    days_back = request.args.get('days', 30, type=int)
    
    since_date = datetime.now() - timedelta(days=days_back)
    
    # Total study hours
    sessions = StudySession.query.filter_by(user_id=user_id).filter(
        StudySession.date >= since_date.date()
    ).all()
    
    total_hours = sum(s.duration_mins for s in sessions) / 60
    
    # Study by module
    module_stats = {}
    for module in Module.query.filter_by(user_id=user_id).all():
        module_sessions = [s for s in sessions if s.module_id == module.id]
        module_stats[module.name] = {
            'hours': sum(s.duration_mins for s in module_sessions) / 60,
            'sessions': len(module_sessions),
            'avg_effectiveness': sum(s.effectiveness for s in module_sessions) / len(module_sessions) if module_sessions else 0
        }
    
    # Study streak
    sorted_sessions = sorted(sessions, key=lambda x: x.date, reverse=True)
    streak = 0
    if sorted_sessions:
        current_date = datetime.now().date()
        for i in range((datetime.now() - timedelta(days=30)).date().toordinal(), current_date.toordinal() + 1):
            check_date = datetime.fromordinal(i).date()
            if any(s.date == check_date for s in sorted_sessions):
                streak += 1
            else:
                break
    
    return jsonify({
        'total_hours': total_hours,
        'total_sessions': len(sessions),
        'module_stats': module_stats,
        'streak': streak,
        'avg_effectiveness': sum(s.effectiveness for s in sessions) / len(sessions) if sessions else 0
    })


# ============================================================================
# ROUTES - ADMIN
# ============================================================================

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    """Admin dashboard"""
    users = User.query.all()
    total_modules = Module.query.count()
    total_sessions = StudySession.query.count()
    
    return render_template('admin_dashboard.html', users=users, total_modules=total_modules, total_sessions=total_sessions)


@app.route('/api/admin/users', methods=['GET'])
@admin_required
def admin_get_users():
    """Get all users for admin"""
    users = User.query.all()
    return jsonify([u.to_dict() for u in users])


@app.route('/api/admin/user/<int:user_id>/stats', methods=['GET'])
@admin_required
def admin_get_user_stats(user_id):
    """Get specific user stats for admin"""
    user = User.query.get_or_404(user_id)
    modules = Module.query.filter_by(user_id=user_id).all()
    sessions = StudySession.query.filter_by(user_id=user_id).all()
    
    return jsonify({
        'user': user.to_dict(),
        'modules_count': len(modules),
        'sessions_count': len(sessions),
        'total_hours': sum(s.duration_mins for s in sessions) / 60,
        'modules': [m.to_dict() for m in modules[:10]]
    })


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def server_error(e):
    db.session.rollback()
    return jsonify({'error': 'Server error'}), 500


# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create admin user if it doesn't exist
        admin = User.query.filter_by(email='admin@studyassistant.com').first()
        if not admin:
            admin = User(
                email='admin@studyassistant.com',
                name='Admin',
                student_type='Balanced',
                is_admin=True
            )
            admin.set_password('admin123')  # Change this in production!
            db.session.add(admin)
            db.session.commit()
            print("Admin user created: admin@studyassistant.com / admin123")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
