from typing import List

from fastapi import Depends, FastAPI
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from common.database import Base, engine, get_db
from common.events import make_event
from common.kafka import publish
from common.security import require_auth
from services.application_service.models import Application
from services.candidate_service.models import Candidate
from services.job_service.models import Job

app = FastAPI(title="application-service")


class ApplicationIn(BaseModel):
    job_id: int
    candidate_id: int


class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    job_id: int
    candidate_id: int
    status: str


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine, tables=[Application.__table__])


@app.get("/health")
def health():
    return {"status": "ok", "service": "application"}


@app.get("/", response_model=List[ApplicationOut])
def list_applications(db: Session = Depends(get_db), _: str = Depends(require_auth)):
    return db.query(Application).all()


@app.post("/", response_model=ApplicationOut)
async def apply(body: ApplicationIn, db: Session = Depends(get_db), _: str = Depends(require_auth)):
    row = Application(**body.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    await publish("applications", make_event("application.created", {"id": row.id}))
    return row
