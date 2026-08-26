import bcrypt
import jwt
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from backend.app.config import settings
from backend.app.models.user import User
from backend.app.schemas.auth import UserRegister, UserLogin, Token
from backend.app.utils.exceptions import InvalidCredentialsException, DuplicateEntityException, UnauthorizedException

def hash_password(password: str) -> str:
    # Ensure password is under 72 bytes for bcrypt
    pwd_bytes = password.encode('utf-8')[:72]
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        pwd_bytes = plain_password.encode('utf-8')[:72]
        hash_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(pwd_bytes, hash_bytes)
    except Exception:
        return False

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException("Session has expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise UnauthorizedException("Invalid authentication credentials.")

class AuthService:
    @staticmethod
    def register_user(db: Session, user_in: UserRegister) -> User:
        existing = db.query(User).filter(User.email == user_in.email.lower().strip()).first()
        if existing:
            raise DuplicateEntityException("An account with this email address already exists.", code="EMAIL_ALREADY_EXISTS")

        hashed = hash_password(user_in.password)
        db_user = User(
            email=user_in.email.lower().strip(),
            name=user_in.name.strip(),
            hashed_password=hashed,
            role="USER"
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def authenticate_user(db: Session, login_data: UserLogin) -> Token:
        user = db.query(User).filter(User.email == login_data.email.lower().strip()).first()
        if not user or not verify_password(login_data.password, user.hashed_password):
            raise InvalidCredentialsException("Invalid email or password.")

        token = create_access_token({"sub": str(user.id), "email": user.email, "role": user.role})
        return Token(
            access_token=token,
            token_type="bearer",
            user_id=user.id,
            name=user.name,
            email=user.email,
            role=user.role
        )
