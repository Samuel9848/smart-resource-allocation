from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base
import enum

# Enums for status fields
class NeedStatus(enum.Enum):
    OPEN = "open"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    EXPIRED = "expired"

class AssignmentStatus(enum.Enum):
    PENDING_ACCEPT = "pending_accept"
    ACCEPTED = "accepted"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    VERIFIED = "verified"
    REJECTED = "rejected"

class Organization(Base):
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    phone = Column(String(15))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    needs = relationship("Need", back_populates="organization")
    volunteers = relationship("Volunteer", back_populates="organization")

class Need(Base):
    __tablename__ = "needs"
    
    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(50), nullable=False)
    lat = Column(Float, nullable=False)
    lon = Column(Float, nullable=False)
    address = Column(Text)
    urgency_score = Column(Float, default=0.0)
    severity = Column(Integer, default=5)
    population_affected = Column(Integer, default=0)
    time_sensitivity = Column(Integer, default=5)
    resource_gap = Column(Integer, default=5)
    reported_at = Column(DateTime(timezone=True), server_default=func.now())
    last_escalated_at = Column(DateTime(timezone=True))
    status = Column(String(50), default="open")
    volunteer_count_needed = Column(Integer, default=1)
    volunteer_count_assigned = Column(Integer, default=0)
    
    organization = relationship("Organization", back_populates="needs")
    assignments = relationship("Assignment", back_populates="need")

class Volunteer(Base):
    __tablename__ = "volunteers"
    
    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    name = Column(String(100), nullable=False)
    phone = Column(String(15), unique=True, nullable=False)
    email = Column(String(200))
    lat = Column(Float)
    lon = Column(Float)
    max_travel_km = Column(Float, default=10.0)
    skills = Column(Text, default="")
    languages = Column(Text, default="")
    availability = Column(Text, default="")
    avg_rating = Column(Float, default=0.0)
    total_hours = Column(Integer, default=0)
    total_tasks = Column(Integer, default=0)
    verified = Column(Boolean, default=False)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    organization = relationship("Organization", back_populates="volunteers")
    assignments = relationship("Assignment", back_populates="volunteer")

class Assignment(Base):
    __tablename__ = "assignments"
    
    id = Column(Integer, primary_key=True, index=True)
    need_id = Column(Integer, ForeignKey("needs.id"))
    volunteer_id = Column(Integer, ForeignKey("volunteers.id"))
    match_score = Column(Float, default=0.0)
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())
    accepted_at = Column(DateTime(timezone=True))
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    verified_at = Column(DateTime(timezone=True))
    status = Column(String(50), default="pending_accept")
    photo_evidence_url = Column(Text)
    volunteer_notes = Column(Text)
    rating_given = Column(Integer)
    
    need = relationship("Need", back_populates="assignments")
    volunteer = relationship("Volunteer", back_populates="assignments")
