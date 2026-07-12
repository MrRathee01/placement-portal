import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from datetime import timedelta

from flask import Flask, send_from_directory
from config import Config
from extensions import db, jwt, mail, cors, cache, init_redis

def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    
    # Ensure instance folder exists
    os.makedirs(os.path.join(Config.BASE_DIR, 'instance'), exist_ok=True)
    os.makedirs(Config.EXPORT_DIR, exist_ok=True)
    os.makedirs(Config.UPLOAD_DIR, exist_ok=True)
    
    # JWT config — convert seconds to timedelta
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(seconds=app.config['JWT_ACCESS_TOKEN_EXPIRES'])
    
    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    mail.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}, r"/uploads/*": {"origins": "*"}})
    
    # Serve uploaded files (resumes)
    @app.route('/uploads/<path:filename>')
    def serve_upload(filename):
        return send_from_directory(Config.UPLOAD_DIR, filename)
    
    # Initialize caching (non-blocking — works even without Redis)
    try:
        app.config['CACHE_TYPE'] = 'RedisCache'
        app.config['CACHE_REDIS_URL'] = app.config['REDIS_URL']
        app.config['CACHE_DEFAULT_TIMEOUT'] = 300
        cache.init_app(app)
    except Exception:
        app.config['CACHE_TYPE'] = 'SimpleCache'
        cache.init_app(app)
    
    # Initialize Redis for manual operations (non-blocking)
    init_redis(app)
    
    # Register routes
    from routes import register_routes
    register_routes(app)
    
    # Serve frontend (in production or dev)
    frontend_dist = os.path.join(os.path.dirname(Config.BASE_DIR), 'frontend', 'dist')
    
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_frontend(path):
        if path and os.path.exists(os.path.join(frontend_dist, path)):
            return send_from_directory(frontend_dist, path)
        index_path = os.path.join(frontend_dist, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(frontend_dist, 'index.html')
        return '<h1>Placement Portal API</h1><p>Frontend not built. Run <code>cd frontend && npm run build</code></p>', 200
    
    # Create tables
    with app.app_context():
        from models import User, Company, Student, JobPosition, Application, Placement
        db.create_all()
    
    return app

# ─── Celery Setup ─────────────────────────────────────────────

def make_celery(app=None):
    if app is None:
        app = create_app()
    
    try:
        from celery import Celery
        from celery.schedules import crontab
        
        celery = Celery(
            app.import_name,
            broker=app.config['CELERY_BROKER_URL'],
            backend=app.config['CELERY_RESULT_BACKEND']
        )
        
        celery_conf = {k: v for k, v in app.config.items() if not k.startswith('CELERY_')}
        celery.conf.update(celery_conf)
        
        # ── Scheduled tasks (Celery Beat) ──
        celery.conf.beat_schedule = {
            'daily-reminder': {
                'task': 'tasks.send_daily_reminders',
                'schedule': crontab(hour=8, minute=0),  # Every day at 8 AM
            },
            'monthly-report': {
                'task': 'tasks.send_monthly_report',
                'schedule': crontab(day_of_month=1, hour=9, minute=0),  # 1st of month
            },
        }
        
        # ── Flask app context for Celery tasks ──
        class ContextTask(celery.Task):
            def __call__(self, *args, **kwargs):
                with app.app_context():
                    return self.run(*args, **kwargs)
        
        celery.Task = ContextTask
        
        # ── Register task functions ──
        @celery.task(name='tasks.send_daily_reminders')
        def daily_reminder_task():
            from tasks.daily_reminder import send_daily_reminders
            send_daily_reminders(app)
        
        @celery.task(name='tasks.send_monthly_report')
        def monthly_report_task():
            from tasks.monthly_report import generate_monthly_report
            generate_monthly_report(app)
        
        @celery.task(name='tasks.generate_csv_export')
        def csv_export_task(user_id):
            from tasks.csv_export import generate_csv_export_task
            return generate_csv_export_task(app, user_id)
        
        return celery
    except ImportError:
        print("[WARN] Celery not installed. Background jobs disabled.")
        return None

# ─── Run ──────────────────────────────────────────────────────

app = create_app()

try:
    celery = make_celery(app)
except Exception as e:
    print(f"[WARN] Celery setup failed: {e}. Background jobs disabled.")
    celery = None

if __name__ == '__main__':
    print("\n[PLACEMENT PORTAL] Backend Server")
    print("=" * 50)
    print(f"Server: http://localhost:5000")
    print(f"API Base: http://localhost:5000/api/")
    print("=" * 50)
    app.run(debug=True, port=5000)
