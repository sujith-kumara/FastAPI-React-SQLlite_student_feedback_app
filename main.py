from fastapi import FastAPI, Depends
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

DATABASE_URL = "sqlite:///./feedback.db"

# SQLAlchemy setup
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class FeedbackDB(Base):
    __tablename__ = "feedback"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String)
    message = Column(String)

Base.metadata.create_all(bind=engine)

# FastAPI setup
app = FastAPI()

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to frontend URL after deployment
    allow_methods=["*"],
    allow_headers=["*"],
)

class Feedback(BaseModel):
    name: str
    email: str
    message: str

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {"message": "Welcome to Feedback API"}

@app.post("/feedback")
def create_feedback(feedback: Feedback, db: Session = Depends(get_db)):
    fb = FeedbackDB(**feedback.dict())
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return {"message": "Feedback received!"}

@app.get("/feedback")
def get_feedback(db: Session = Depends(get_db)):
    feedbacks = db.query(FeedbackDB).all()
    return [{"name": f.name, "email": f.email, "message": f.message} for f in feedbacks]
