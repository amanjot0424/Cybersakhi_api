from datetime import datetime, timedelta, UTC
from typing import Optional, Union
from jose import jwt, JWTError
from passlib.context import CryptContext
from src.config import settings
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from src.models import UserRole

# Configure passlib to utilize bcrypt for password security hashing routines
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Generates a secure, salted cryptographic hash of a raw text password."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain text password attempt against the saved database hash."""
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Encodes and cryptographically signs a stateless JSON Web Token (JWT).
    Encapsulates user payload details like email, ID, and organizational role.
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # Update payload payload with calculated system expiration timestamp
    to_encode.update({"exp": expire})
    
    # Generate token signature using the secure environment key signature
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return {"email": payload.get("sub"), "user_id": payload.get("user_id"), "role": payload.get("role")}
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    


def require_admin(current_user: dict = Depends(get_current_user)):
    """
    Dependency to enforce strict Role-Based Access Control (RBAC).
    Raises a 403 Forbidden exception if a non-admin attempts access.
    """
    if current_user.get("role") != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Administrative privileges are required to access this resource."
        )
    return current_user