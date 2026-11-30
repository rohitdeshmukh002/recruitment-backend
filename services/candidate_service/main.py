import os
import uuid
from typing import List

from fastapi import Depends, FastAPI, File, Form, UploadFile
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from common.config import settings
from common.database import Base, engine, get_db
from common.security import require_auth
from services.candidate_service.models import Candidate

app = FastAPI(title="candidate-service")


class CandidateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    email: str
    skills: str
    resume_path: str


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok", "service": "candidate"}


@app.get("/", response_model=List[CandidateOut])
def list_candidates(db: Session = Depends(get_db), _: str = Depends(require_auth)):
    return db.query(Candidate).all()


@app.post("/", response_model=CandidateOut)
async def create_candidate(
    full_name: str = Form(...),
    email: str = Form(...),
    skills: str = Form(""),
    resume: UploadFile = File(None),
    db: Session = Depends(get_db),
    _: str = Depends(require_auth),
):
    resume_path = ""
    if resume and resume.filename:
        os.makedirs(settings.upload_dir, exist_ok=True)
        name = "{}_{}".format(uuid.uuid4(), resume.filename)
        path = os.path.join(settings.upload_dir, name)
        with open(path, "wb") as f:
            f.write(await resume.read())
        resume_path = path
    candidate = Candidate(full_name=full_name, email=email, skills=skills, resume_path=resume_path)
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return candidate
