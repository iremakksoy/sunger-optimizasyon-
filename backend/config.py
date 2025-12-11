"""
Veritabanı ve uygulama yapılandırması
"""
import os
from dotenv import load_dotenv

load_dotenv()

# PostgreSQL Veritabanı Ayarları
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'sponge_optimization'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'irem123'),
    'port': int(os.getenv('DB_PORT', 5432))
}

# Uygulama Ayarları
APP_CONFIG = {
    'title': 'Sünger Kesim Optimizasyonu API',
    'version': '1.0.0',
    'debug': os.getenv('DEBUG', 'False').lower() == 'true'
}

# API Ayarları
API_PREFIX = '/api'

# Google OAuth Ayarları
GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID', '')
GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET', '')
GOOGLE_REDIRECT_URI = os.getenv('GOOGLE_REDIRECT_URI', 'http://localhost:3000/auth/google/callback')

# JWT Ayarları
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-this-in-production-min-32-chars')
JWT_ALGORITHM = os.getenv('JWT_ALGORITHM', 'HS256')
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRE_MINUTES', '1440'))  # 24 saat

