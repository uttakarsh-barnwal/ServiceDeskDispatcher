import os
import datetime
from typing import Optional
import jwt
from fastapi import Request, Depends
from sqlalchemy.orm import Session
from dotenv import load_dotenv

# Load environment configuration first
load_dotenv()

from database import get_db
from models import AdminUser

JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError(
        "JWT_SECRET environment variable is missing. "
        "The application cannot start without a secure secret key."
    )

JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

class NotAuthenticatedException(Exception):
    pass

def create_access_token(data: dict, expires_delta: Optional[datetime.timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.datetime.utcnow() + expires_delta
    else:
        expire = datetime.datetime.utcnow() + datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def get_current_user_from_token(token: str, db: Session) -> Optional[AdminUser]:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
        return db.query(AdminUser).filter(AdminUser.username == username).first()
    except jwt.PyJWTError:
        return None

def get_current_user_api(request: Request, db: Session = Depends(get_db)) -> AdminUser:
    token = request.cookies.get("access_token")
    if not token:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    user = get_current_user_from_token(token, db)
    if not user:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    return user

def get_current_user_html(request: Request, db: Session = Depends(get_db)) -> AdminUser:
    token = request.cookies.get("access_token")
    if not token:
        raise NotAuthenticatedException()
    user = get_current_user_from_token(token, db)
    if not user:
        raise NotAuthenticatedException()
    return user
