from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from src.database import get_db
from src.schemas import IncidentReport, IncidentResponse
from src.security import get_current_user
from src.services.incident_service import prepare_incident
from src.models import Incident

router = APIRouter(prefix="/incidents", tags=["Citizen Reporting"])

@router.post("/report", response_model=IncidentResponse, status_code=status.HTTP_201_CREATED)
def report_incident(data: IncidentReport, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    # Defensive check: Ensure only Citizens can submit standard reports
    if current_user["role"] != "Citizen":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrators cannot file incident reports. Please use a Citizen account."
        )

    # Use factory service logic to structure the model item
    incident = prepare_incident(data, current_user["user_id"])
    
    try:
        db.add(incident)
        db.commit()      # ◄ Force transaction write lock execution to database file
        db.refresh(incident)
        return incident
    except Exception as e:
        db.rollback()    # Roll back transactions on database locks
        raise HTTPException(status_code=500, detail=f"Database sync failure: {str(e)}")

@router.get("/my", response_model=list[IncidentResponse])
def get_my_incidents(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return db.query(Incident).filter(Incident.reporter_id == current_user["user_id"]).all()

@router.get("/{tracking_id}", response_model=IncidentResponse)
def get_incident_by_tracking_id(tracking_id: str, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    incident = db.query(Incident).filter(
        Incident.tracking_id == tracking_id, 
        Incident.reporter_id == current_user["user_id"]
    ).first()
    
    if not incident:
        raise HTTPException(status_code=404, detail="Incident tracking code not found or access denied.")
    return incident