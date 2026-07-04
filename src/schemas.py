from datetime import datetime
from typing import Optional, Dict
from pydantic import BaseModel, EmailStr, Field
from src.models import UserRole, IncidentStatus

# --- User/Auth Schemas ---
class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: Optional[UserRole] = UserRole.CITIZEN

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: UserRole
    created_at: datetime

    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

# --- Incident Schemas ---
class IncidentReport(BaseModel):
    title: str = Field(..., min_length=5, max_length=100)
    description: str = Field(..., min_length=20)
    category: str
    loss_amount: float = Field(0.0, ge=0.0)

class IncidentResponse(BaseModel):
    id: int
    tracking_id: str
    title: str
    description: str
    category: str
    loss_amount: float
    priority: str
    status: IncidentStatus
    admin_remark: Optional[str] = None
    reporter_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class AdminStatusUpdate(BaseModel):
    status: IncidentStatus
    admin_remark: str = Field(..., min_length=5, max_length=500)


class DashboardStatsResponse(BaseModel):
    total_incidents: int
    total_financial_loss: float
    priority_distribution: Dict[str, int]
    status_distribution: Dict[str, int]
    category_distribution: Dict[str, int]