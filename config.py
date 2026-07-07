import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# On Vercel the filesystem is read-only except /tmp
IS_VERCEL = os.environ.get('VERCEL') == '1'

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'mediai-super-secret-key-2024-change-in-production'

    if IS_VERCEL:
        SQLALCHEMY_DATABASE_URI = 'sqlite:////tmp/mediai/mediAI.db'
    else:
        SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
            f"sqlite:///{os.path.join(BASE_DIR, 'database', 'mediAI.db')}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    AI_MODELS_DIR = '/tmp/mediai/ai_models' if IS_VERCEL else os.path.join(BASE_DIR, 'ai_models', 'saved')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB upload limit
