from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models

router = APIRouter(prefix="/api/volunteers", tags=["volunteers"])

@router.post("/")
def register_volunteer(
    name: str,
    phone: str,
    email: str = None,
    lat: float = None,
    lon: float = None,
    skills: str = "",
    max_travel_km: float = 10.0,
    db: Session = Depends(get_db)
):
    # Check if phone exists
    existing = db.query(models.Volunteer).filter(models.Volunteer.phone == phone).first()
    if existing:
        raise HTTPException(status_code=400, detail="Phone already registered")
    
    # Create default organization if none exists
    org = db.query(models.Organization).first()
    if not org:
        org = models.Organization(name="Default NGO", email="admin@example.com")
        db.add(org)
        db.commit()
        db.refresh(org)
    
    volunteer = models.Volunteer(
        organization_id=org.id,
        name=name,
        phone=phone,
        email=email,
        lat=lat,
        lon=lon,
        skills=skills,
        max_travel_km=max_travel_km,
        verified=True
    )
    
    db.add(volunteer)
    db.commit()
    db.refresh(volunteer)
    return volunteer

@router.get("/")
def get_volunteers(db: Session = Depends(get_db)):
    volunteers = db.query(models.Volunteer).filter(models.Volunteer.active == True).all()
    return volunteers
