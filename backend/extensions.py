from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_mail import Mail
from flask_cors import CORS
from flask_caching import Cache
import redis

db = SQLAlchemy()
jwt = JWTManager()
mail = Mail()
cors = CORS()
cache = Cache()
redis_client = None

def init_redis(app):
    """Initialize Redis connection. Non-blocking — app works even if Redis is down."""
    global redis_client
    try:
        redis_client = redis.from_url(app.config['REDIS_URL'], decode_responses=True)
        redis_client.ping()
        print("[OK] Redis connected successfully")
    except Exception as e:
        print(f"[WARN] Redis not available: {e}. Caching will be disabled.")
        redis_client = None
    return redis_client
