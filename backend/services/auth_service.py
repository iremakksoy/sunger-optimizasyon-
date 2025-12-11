"""
Authentication servisleri
"""
from database import Database
from typing import Optional, Dict
import jwt
from datetime import datetime, timedelta
from config import JWT_SECRET_KEY, JWT_ALGORITHM

class AuthService:
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """JWT token oluştur"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(days=1)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> dict:
        """JWT token'ı doğrula"""
        try:
            payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            raise ValueError("Token süresi dolmuş")
        except jwt.JWTError:
            raise ValueError("Geçersiz token")
    
    @staticmethod
    def get_user_by_email(email: str) -> Optional[Dict]:
        """Email ile kullanıcı bul"""
        return Database.execute_one(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )
    
    @staticmethod
    def get_user_by_google_id(google_id: str) -> Optional[Dict]:
        """Google ID ile kullanıcı bul"""
        return Database.execute_one(
            "SELECT * FROM users WHERE google_id = %s",
            (google_id,)
        )
    
    @staticmethod
    def create_user(email: str, name: str, google_id: str, picture_url: Optional[str] = None) -> Dict:
        """Yeni kullanıcı oluştur"""
        result = Database.execute_one(
            """
            INSERT INTO users (email, name, google_id, picture_url, last_login)
            VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP)
            RETURNING id, email, name, picture_url, role
            """,
            (email, name, google_id, picture_url)
        )
        return dict(result)
    
    @staticmethod
    def update_user_last_login(user_id: int):
        """Kullanıcının son giriş zamanını güncelle"""
        Database.execute_query(
            "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = %s",
            (user_id,),
            fetch=False
        )

