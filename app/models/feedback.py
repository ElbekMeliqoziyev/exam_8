from sqlalchemy import Integer, String, DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.session import Base
from datetime import datetime
from app.models.student import Student
from app.models.course import Course

class Feedback(Base):
    __tablename__ = "feedbacks"

    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id : Mapped[int] = mapped_column(Integer,ForeignKey("students.id"))
    course_id : Mapped[int] = mapped_column(Integer,ForeignKey("courses.id"))
    content : Mapped[str] = mapped_column(String(250))
    created_at : Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    student: Mapped["Student"] = relationship(back_populates="feedbacks")
    course: Mapped["Course"] = relationship(back_populates="feedbacks")






