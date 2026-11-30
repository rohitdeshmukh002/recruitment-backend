from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from common.database import Base


class Candidate(Base):
    __tablename__ = "candidates"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    skills: Mapped[str] = mapped_column(Text, default="")
    resume_path: Mapped[str] = mapped_column(String(512), default="")
