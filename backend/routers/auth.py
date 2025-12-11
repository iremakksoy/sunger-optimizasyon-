"""
Authentication API endpoint'leri - Google OAuth
"""
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer
from typing import Optional
from database import Database
from config import JWT_SECRET_KEY, JWT_ALGORITHM, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET
from pydantic import BaseModel
import jwt
from datetime import datetime, timedelta
import requests

router = APIRouter(prefix="/auth", tags=["auth"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

class GoogleTokenRequest(BaseModel):
    token: str  # Google ID token

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    picture_url: Optional[str]
    role: str

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """JWT token oluştur"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=1)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def verify_google_token(token: str) -> dict:
    """Google ID token'ını doğrula ve kullanıcı bilgilerini al"""
    try:
        # Google token verification endpoint
        response = requests.get(
            f"https://oauth2.googleapis.com/tokeninfo?id_token={token}"
        )
        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Geçersiz Google token"
            )
        
        token_info = response.json()
        
        # Token'ın bizim client_id için olduğunu kontrol et
        if token_info.get('aud') != GOOGLE_CLIENT_ID:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Geçersiz token (yanlış client ID)"
            )
        
        return {
            'email': token_info.get('email'),
            'name': token_info.get('name', ''),
            'google_id': token_info.get('sub'),
            'picture_url': token_info.get('picture')
        }
    except requests.RequestException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Google token doğrulanamadı: {str(e)}"
        )

async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """JWT token'dan kullanıcı bilgisini al"""
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Geçersiz token"
            )
        
        user = Database.execute_one(
            "SELECT id, email, name, picture_url, role, is_active FROM users WHERE id = %s",
            (user_id,)
        )
        
        if not user or not user.get('is_active'):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Kullanıcı bulunamadı veya aktif değil"
            )
        
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token süresi dolmuş"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz token"
        )

@router.post("/google", response_model=TokenResponse)
async def google_login(token_request: GoogleTokenRequest):
    """Google OAuth ile giriş"""
    try:
        # Google token'ı doğrula
        google_user_info = verify_google_token(token_request.token)
        
        email = google_user_info['email']
        name = google_user_info['name']
        google_id = google_user_info['google_id']
        picture_url = google_user_info.get('picture_url')
        
        # Kullanıcıyı bul veya oluştur
        user = Database.execute_one(
            "SELECT id, email, name, picture_url, role, is_active FROM users WHERE email = %s",
            (email,)
        )
        
        if user:
            # Mevcut kullanıcıyı güncelle
            Database.execute_query(
                """
                UPDATE users 
                SET name = %s, google_id = %s, picture_url = %s, 
                    last_login = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                """,
                (name, google_id, picture_url, user['id']),
                fetch=False
            )
            user_id = user['id']
            user_role = user.get('role', 'user')
        else:
            # Yeni kullanıcı oluştur
            result = Database.execute_one(
                """
                INSERT INTO users (email, name, google_id, picture_url, role, last_login)
                VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                RETURNING id, email, name, picture_url, role
                """,
                (email, name, google_id, picture_url, 'user')
            )
            user_id = result['id']
            user_role = result.get('role', 'user')
        
        # JWT token oluştur
        access_token = create_access_token(
            data={"sub": user_id, "email": email, "role": user_role}
        )
        
        # Kullanıcı bilgilerini getir
        user = Database.execute_one(
            "SELECT id, email, name, picture_url, role FROM users WHERE id = %s",
            (user_id,)
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": dict(user)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = str(e)
        traceback_str = traceback.format_exc()
        print(f"❌ Giriş hatası detayları:")
        print(traceback_str)
        
        # Users tablosu hatası kontrolü
        if "does not exist" in error_detail.lower() or "relation" in error_detail.lower():
            error_detail = "Users tablosu bulunamadı! Lütfen database_migration_add_users.sql dosyasını çalıştırın."
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_detail
        )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Mevcut kullanıcı bilgisini getir"""
    return current_user

@router.post("/logout")
async def logout():
    """Çıkış yap (client-side token'ı silmeli)"""
    return {"message": "Çıkış başarılı"}

