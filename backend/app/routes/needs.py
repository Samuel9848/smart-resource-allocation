from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models

router = APIRouter(prefix="/api/needs", tags=["needs"])

@router.post("/")
def create_need(
    title: str,
    description: str,
    category: str,
    lat: float,
    lon: float,
    severity: int = 5,
    db: Session = Depends(get_db)
):
    # Create default organization if none exists
    org = db.query(models.Organization).first()
    if not org:
        org = models.Organization(name="Default NGO", email="admin@example.com")
        db.add(org)
        db.commit()
        db.refresh(org)
    
    urgency_score = (severity / 10) * 100
    
    need = models.Need(
        organization_id=org.id,
        title=title,
        description=description,
        category=category,
        lat=lat,
        lon=lon,
        severity=severity,
        urgency_score=urgency_score
    )
    
    db.add(need)
    db.commit()
    db.refresh(need)
    return need

@router.get("/")
def get_needs(db: Session = Depends(get_db)):
    needs = db.query(models.Need).filter(models.Need.status == "open").all()
    return needs

@router.get("/urgent")
def get_urgent_needs(db: Session = Depends(get_db)):
    needs = db.query(models.Need).filter(
        models.Need.status == "open",
        models.Need.urgency_score >= 70
    ).all()
    return needs
