from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from ..database import get_db
from ..models import Need, Volunteer, Assignment, NeedStatus, AssignmentStatus

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get key metrics for dashboard"""
    
    # Open needs
    open_needs = db.query(Need).filter(Need.status == NeedStatus.OPEN).count()
    
    # High urgency needs (score > 70)
    high_urgency = db.query(Need).filter(
        Need.urgency_score >= 70,
        Need.status == NeedStatus.OPEN
    ).count()
    
    # Active volunteers
    active_volunteers = db.query(Volunteer).filter(
        Volunteer.active == True,
        Volunteer.verified == True
    ).count()
    
    # Tasks completed today
    today = datetime.utcnow().date()
    tasks_completed_today = db.query(Assignment).filter(
        func.date(Assignment.completed_at) == today,
        Assignment.status == AssignmentStatus.COMPLETED
    ).count()
    
    # Average response time (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    assignments = db.query(Assignment).filter(
        Assignment.assigned_at >= thirty_days_ago,
        Assignment.accepted_at.isnot(None)
    ).all()
    
    avg_response_time = None
    if assignments:
        total_seconds = sum(
            (a.accepted_at - a.assigned_at).total_seconds()
            for a in assignments
        )
        avg_response_time = total_seconds / len(assignments) / 3600  # Hours
    
    return {
        'open_needs': open_needs,
        'high_urgency_needs': high_urgency,
        'active_volunteers': active_volunteers,
        'tasks_completed_today': tasks_completed_today,
        'avg_response_time_hours': round(avg_response_time, 1) if avg_response_time else None,
        'volunteer_utilization': round((active_volunteers / max(1, open_needs)) * 100, 1)
    }

@router.get("/heatmap-data")
def get_heatmap_data(db: Session = Depends(get_db)):
    """Get GeoJSON data for heatmap visualization"""
    
    needs = db.query(Need).filter(
        Need.status.in_([NeedStatus.OPEN, NeedStatus.ASSIGNED, NeedStatus.IN_PROGRESS])
    ).all()
    
    features = []
    for need in needs:
        features.append({
            'type': 'Feature',
            'geometry': {
                'type': 'Point',
                'coordinates': [need.lon, need.lat]
            },
            'properties': {
                'id': str(need.id),
                'title': need.title,
                'urgency_score': need.urgency_score,
                'urgency_level': get_urgency_level(need.urgency_score),
                'category': need.category.value,
                'status': need.status.value
            }
        })
    
    return {
        'type': 'FeatureCollection',
        'features': features
    }

def get_urgency_level(score: float) -> str:
    if score >= 80:
        return 'critical'
    elif score >= 60:
        return 'high'
    elif score >= 40:
        return 'medium'
    else:
        return 'low'