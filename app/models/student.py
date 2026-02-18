from sqlalchemy import Integer, String, Boolean, func, DateTime, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from db.session import Base
from app.models.enrollment import Enrollment
from app.models.feedback import Feedback


class Roles(str, Enum):
    admin = "admin"
    student = "student"
    public = "public"

class Student(Base):
    __tablename__ = "students"

    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name : Mapped[str] = mapped_column(String(150), nullable=False)
    email : Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    login : Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash : Mapped[str] = mapped_column(String(200), nullable=False)
    role : Mapped[Roles] = mapped_column(Enum(Roles), server_default="student")
    is_active : Mapped[bool] = mapped_column(Boolean, server_default=True)
    created_at : Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    enrollments: Mapped[list["Enrollment"]] = relationship(back_populates="student", cascade="all, delete-orphan")
    feedbacks: Mapped[list["Feedback"]] = relationship(back_populates="student", cascade="all, delete-orphan")

    def __repr__(self):
        return self.full_name
     

