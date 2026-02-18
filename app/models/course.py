from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column,relationship
from db.session import Base
from app.models.enrollment import Enrollment
from app.models.feedback import Feedback


class Course(Base):
    __tablename__ = "courses"

    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    title : Mapped[str] = mapped_column(String(50), nullable=False)
    description : Mapped[str] = mapped_column(String(250), nullable=False)
    duration_months : Mapped[int] = mapped_column(Integer, nullable=False)

    enrollments: Mapped[list["Enrollment"]] = relationship(back_populates="course", cascade="all, delete-orphan")
    feedbacks: Mapped[list["Feedback"]] = relationship(back_populates="course", cascade="all, delete-orphan")

    def __repr__(self):
        return self.title