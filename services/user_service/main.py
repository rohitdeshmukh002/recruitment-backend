from typing import List

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from common.database import get_db
from common.security import require_auth
from services.auth_service.models import User

app = FastAPI(title="user-service")


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str
    role: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "user"}


@app.get("/me", response_model=UserOut)
def me(email: str = Depends(require_auth), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.get("/", response_model=List[UserOut])
def list_users(email: str = Depends(require_auth), db: Session = Depends(get_db)):
    return db.query(User).all()
