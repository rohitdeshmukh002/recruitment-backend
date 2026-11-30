from typing import List

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from common.database import Base, engine, get_db
from common.events import make_event
from common.kafka import publish
from common.security import require_auth
from services.job_service.models import Job

app = FastAPI(title="job-service")


class JobIn(BaseModel):
    title: str
    description: str = ""
    location: str = ""


class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    location: str
    status: str


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok", "service": "job"}


@app.get("/", response_model=List[JobOut])
def list_jobs(db: Session = Depends(get_db)):
    return db.query(Job).all()


@app.post("/", response_model=JobOut)
async def create_job(body: JobIn, db: Session = Depends(get_db), _: str = Depends(require_auth)):
    job = Job(**body.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    await publish("jobs", make_event("job.created", {"id": job.id, "title": job.title}))
    return job


@app.get("/{job_id}", response_model=JobOut)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
