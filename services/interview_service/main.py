from datetime import datetime
from typing import List

from fastapi import Depends, FastAPI
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from common.database import Base, engine, get_db
from common.security import require_auth
from services.application_service.models import Application
from services.candidate_service.models import Candidate
from services.interview_service.models import Interview
from services.job_service.models import Job

app = FastAPI(title="interview-service")


class InterviewIn(BaseModel):
    application_id: int
    scheduled_at: datetime
    mode: str = "online"


class InterviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    application_id: int
    scheduled_at: datetime
    mode: str
    status: str


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine, tables=[Interview.__table__])


@app.get("/health")
def health():
    return {"status": "ok", "service": "interview"}


@app.get("/", response_model=List[InterviewOut])
def list_interviews(db: Session = Depends(get_db), _: str = Depends(require_auth)):
    return db.query(Interview).all()


@app.post("/", response_model=InterviewOut)
def schedule(body: InterviewIn, db: Session = Depends(get_db), _: str = Depends(require_auth)):
    row = Interview(**body.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
