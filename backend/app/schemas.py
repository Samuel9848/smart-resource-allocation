from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from uuid import UUID
from .models import NeedCategory, NeedStatus, AssignmentStatus

# Need Schemas
class NeedCreate(BaseModel):
    title: str
    description: str
    category: NeedCategory
    lat: float
    lon: float
    address: Optional[str] = None
    severity: int = Field(ge=1, le=10, default=5)
    population_affected: int = 0
    time_sensitivity: int = Field(ge=1, le=10, default=5)
    resource_gap: int = Field(ge=1, le=10, default=5)
    volunteer_count_needed: int = Field(ge=1, default=1)

class NeedResponse(NeedCreate):
    id: UUID
    organization_id: UUID
    urgency_score: float
    status: NeedStatus
    reported_at: datetime
    last_escalated_at: Optional[datetime]
    volunteer_count_assigned: int
    
    class Config:
        from_attributes = True

# Volunteer Schemas
class VolunteerCreate(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    max_travel_km: float = 10.0
    skills: List[str] = []
    languages: List[str] = []
    availability: Dict = {}
    
class VolunteerResponse(VolunteerCreate):
    id: UUID
    organization_id: UUID
    avg_rating: float
    total_hours: int
    total_tasks: int
    verified: bool
    active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Assignment Schemas
class AssignmentCreate(BaseModel):
    need_id: UUID
    volunteer_id: UUID

class AssignmentResponse(BaseModel):
    id: UUID
    need_id: UUID
    volunteer_id: UUID
    match_score: float
    status: AssignmentStatus
    assigned_at: datetime
    accepted_at: Optional[datetime]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    verified_at: Optional[datetime]
    
    class Config:
        from_attributes = True

# Matching Request
class MatchRequest(BaseModel):
    need_id: UUID
    top_k: int = 5

class MatchResponse(BaseModel):
    need: NeedResponse
    matches: List[Dict]  # List of volunteer dicts with match_score