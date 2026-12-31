from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine, get_db
from app.models import PomodoroSession
from app.schemas import SessionCreate, SessionResponse

app = FastAPI(
    title="Smart Pomodoro API",
    description="Backend API for Smart Pomodoro Productivity System",
    version="1.0.0"
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Allow React frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Smart Pomodoro API is running!"}


@app.get("/api/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(__import__("sqlalchemy").text("SELECT 1"))
    return {"status": "healthy", "database": "connected"}


@app.post("/api/sessions", response_model=SessionResponse)
def create_session(
    session: SessionCreate,
    db: Session = Depends(get_db)
):
    if session.session_type not in ["study", "break"]:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Invalid session type")

    if session.duration_minutes < 1:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Duration must be positive")

    new_session = PomodoroSession(**session.model_dump())

    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    return new_session


@app.get("/api/sessions", response_model=list[SessionResponse])
def get_sessions(db: Session = Depends(get_db)):
    return (
        db.query(PomodoroSession)
        .order_by(PomodoroSession.created_at.desc())
        .all()
    )