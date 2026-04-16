import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Use SQLite for deployment (or PostgreSQL in production)
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./resource.db')
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

app = FastAPI(title="Smart Resource Allocation API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple models
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.sql import func

class Need(Base):
    __tablename__ = "needs"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(50), nullable=False)
    lat = Column(Float, nullable=False)
    lon = Column(Float, nullable=False)
    urgency_score = Column(Float, default=0.0)
    severity = Column(Integer, default=5)
    status = Column(String(50), default="open")
    reported_at = Column(DateTime(timezone=True), server_default=func.now())

class Volunteer(Base):
    __tablename__ = "volunteers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(15), unique=True, nullable=False)
    email = Column(String(200))
    lat = Column(Float)
    lon = Column(Float)
    skills = Column(Text, default="")
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# Create tables
Base.metadata.create_all(bind=engine)

# API Endpoints
@app.get("/")
def root():
    return {
        "message": "Smart Resource Allocation System API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/api/needs/")
def create_need(title: str, description: str, category: str, lat: float, lon: float, severity: int = 5):
    db = SessionLocal()
    urgency_score = (severity / 10) * 100
    need = Need(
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
    db.close()
    return need

@app.get("/api/needs/")
def get_needs():
    db = SessionLocal()
    needs = db.query(Need).filter(Need.status == "open").all()
    db.close()
    return needs

@app.post("/api/volunteers/")
def register_volunteer(name: str, phone: str, email: str = None, lat: float = None, lon: float = None, skills: str = ""):
    db = SessionLocal()
    volunteer = Volunteer(
        name=name,
        phone=phone,
        email=email,
        lat=lat,
        lon=lon,
        skills=skills
    )
    db.add(volunteer)
    db.commit()
    db.refresh(volunteer)
    db.close()
    return volunteer

@app.get("/api/volunteers/")
def get_volunteers():
    db = SessionLocal()
    volunteers = db.query(Volunteer).filter(Volunteer.active == True).all()
    db.close()
    return volunteers

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
