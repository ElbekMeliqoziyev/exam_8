from sqlalchemy import Integer, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.session import Base
from datetime import datetime
from app.models.student import Student
from app.models.course import Course

class Enrollment(Base):
    __tablename__ = "enrollments"

    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id : Mapped[int] = mapped_column(Integer,ForeignKey("students.id"))
    course_id : Mapped[int] = mapped_column(Integer,ForeignKey("courses.id"))
    enrolled_at: Mapped[datetime] = mapped_column(server_default=func.now())

    student: Mapped["Student"] = relationship(back_populates="enrollments")
    course: Mapped["Course"] = relationship(back_populates="enrollments")