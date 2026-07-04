from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from src.database import get_db
from src.models import Incident, IncidentStatus
from src.schemas import IncidentResponse, AdminStatusUpdate, DashboardStatsResponse
from src.security import require_admin

router = APIRouter(prefix="/admin/incidents", tags=["Administrative Control Hub"])

@router.get("/", response_model=list[IncidentResponse])
def get_all_incidents(
    status: Optional[IncidentStatus] = None,
    priority: Optional[str] = None,
    category: Optional[str] = None,
    search: Optional[str] = Query(None, description="Search terms across Title or Description fields"),
    db: Session = Depends(get_db),
    _admin = Depends(require_admin)  # Secures the entire endpoint
):
    """Fetches all reported incidents globally with advanced multi-conditional filtering and text search capabilities."""
    query = db.query(Incident)
    
    # Apply strict parameter filters if provided
    if status:
        query = query.filter(Incident.status == status)
    if priority:
        query = query.filter(Incident.priority == priority)
    if category:
        query = query.filter(Incident.category == category)
        
    # Implement case-insensitive text searching across title and description keywords
    if search:
        query = query.filter(
            Incident.title.ilike(f"%{search}%") | 
            Incident.description.ilike(f"%{search}%")
        )
        
    return query.all()

@router.get("/{id}", response_model=IncidentResponse)
def get_incident_by_id(id: int, db: Session = Depends(get_db), _admin = Depends(require_admin)):
    """Allows administrators to inspect any incident record via its internal database integer key."""
    incident = db.query(Incident).filter(Incident.id == id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident record not found.")
    return incident

@router.patch("/{id}", response_model=IncidentResponse)
def update_incident_status(
    id: int, 
    update_data: AdminStatusUpdate, 
    db: Session = Depends(get_db), 
    _admin = Depends(require_admin)
):
    """Updates the processing status of a target ticket and appends mandatory investigation remarks."""
    incident = db.query(Incident).filter(Incident.id == id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident record not found.")
        
    # Mutate state variables
    incident.status = update_data.status
    incident.admin_remark = update_data.admin_remark
    
    db.commit()
    db.refresh(incident)
    return incident

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_incident(id: int, db: Session = Depends(get_db), _admin = Depends(require_admin)):
    """Permanently purges a catastrophic or erroneous incident record entirely out of live database storage."""
    incident = db.query(Incident).filter(Incident.id == id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident record not found.")
        
    db.delete(incident)
    db.commit()
    return None

@router.get("/dashboard/stats", response_model=DashboardStatsResponse)
def get_dashboard_statistics(
    db: Session = Depends(get_db),
    _admin = Depends(require_admin)
):
    """
    Computes high-level aggregated matrix summaries across all logged cybercrime incidents.
    Provides data distributions tailored for instant dashboard visualization.
    """
    # 1. Calculate Core High-Level Metrics
    total_count = db.query(func.count(Incident.id)).scalar() or 0
    total_loss = db.query(func.sum(Incident.loss_amount)).scalar() or 0.0

    # 2. Compute Priority Distribution (Normal vs High)
    priority_rows = db.query(Incident.priority, func.count(Incident.id)).group_by(Incident.priority).all()
    priority_dist = {row[0]: row[1] for row in priority_rows}

    # 3. Compute Status Distribution (Pending, Under Review, etc.)
    status_rows = db.query(Incident.status, func.count(Incident.id)).group_by(Incident.status).all()
    status_dist = {row[0].value: row[1] for row in status_rows}

    # 4. Compute Category Distribution (Phishing, UPI Fraud, etc.)
    category_rows = db.query(Incident.category, func.count(Incident.id)).group_by(Incident.category).all()
    category_dist = {row[0]: row[1] for row in category_rows}

    return {
        "total_incidents": total_count,
        "total_financial_loss": total_loss,
        "priority_distribution": priority_dist,
        "status_distribution": status_dist,
        "category_distribution": category_dist
    }