from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from src.database import get_db
from src.models import User
from src.schemas import UserRegister, UserResponse, TokenResponse
from src.security import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication System"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_in: UserRegister, db: Session = Depends(get_db)):
    """Registers new user profiles, verifying email uniqueness and hashing passwords."""
    # Enforce global database unique checks on email identities
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address is already registered."
        )
    
    # Transform raw registration inputs into hashed database record structures
    new_user = User(
        name=user_in.name,
        email=user_in.email,
        hashed_password=hash_password(user_in.password),
        role=user_in.role
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=TokenResponse)
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),  # ◄ Swap out Pydantic for this form handler
    db: Session = Depends(get_db)
):
    """Validates login credentials via form fields, producing a signed JWT token on success."""
    # NOTE: OAuth2PasswordRequestForm maps the email address field to form_data.username
    user = db.query(User).filter(User.email == form_data.username).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email credentials or password combination."
        )
    
    # Package up stateless payload profile identifying features into JWT token structures
    token_payload = {
        "sub": user.email,
        "user_id": user.id,
        "role": user.role.value
    }
    
    access_token = create_access_token(data=token_payload)
    return {"access_token": access_token, "token_type": "bearer"}