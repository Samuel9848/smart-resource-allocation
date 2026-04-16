from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Need, Volunteer, Assignment, NeedStatus
from datetime import datetime

router = APIRouter(prefix="/api/assignments", tags=["assignments"])

@router.post("/")
def assign_volunteer(need_id: int, volunteer_id: int, db: Session = Depends(get_db)):
    need = db.query(Need).filter(Need.id == need_id).first()
    if not need:
        raise HTTPException(status_code=404, detail="Need not found")
    
    volunteer = db.query(Volunteer).filter(Volunteer.id == volunteer_id).first()
    if not volunteer:
        raise HTTPException(status_code=404, detail="Volunteer not found")
    
    assignment = Assignment(
        need_id=need_id,
        volunteer_id=volunteer_id,
        match_score=85.0  # Default score for demo
    )
    
    need.status = "assigned"
    need.volunteer_count_assigned += 1
    
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    
    return assignment

@router.put("/{assignment_id}/accept")
def accept_assignment(assignment_id: int, db: Session = Depends(get_db)):
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    assignment.status = "accepted"
    assignment.accepted_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Assignment accepted"}

@router.put("/{assignment_id}/complete")
def complete_assignment(assignment_id: int, notes: str = "", db: Session = Depends(get_db)):
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    assignment.status = "completed"
    assignment.completed_at = datetime.utcnow()
    assignment.notes = notes
    
    # Update volunteer stats
    volunteer = assignment.volunteer
    volunteer.total_tasks += 1
    
    # Mark need as resolved
    need = assignment.need
    need.status = "resolved"
    
    db.commit()
    
    return {"message": "Assignment completed"}
@router.get("/match/{need_id}")
def get_matches(need_id: int, db: Session = Depends(get_db)):
    from ..matching_engine import MatchingEngine
    matches = MatchingEngine.find_best_matches(db, need_id)
    return {"need_id": need_id, "matches": matches}

@router.post("/auto-assign/{need_id}")
def auto_assign(need_id: int, db: Session = Depends(get_db)):
    from ..matching_engine import MatchingEngine
    result = MatchingEngine.auto_assign_volunteers(db, need_id)
    return result
