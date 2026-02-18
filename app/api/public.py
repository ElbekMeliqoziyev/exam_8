from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.student import  Student
from app.models.course import Course
from app.models.feedback import Feedback
from app.schemas.feedback import  FeedbackDetailResponse
from app.schemas.course import CourseResponse

router = APIRouter(prefix="/public", tags=["Public"])

@router.get("/courses", response_model=List[CourseResponse])
async def get_all_courses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    courses = db.query(Course).offset(skip).limit(limit).all()
    return courses


@router.get("/courses/{course_id}", response_model=CourseResponse)
async def get_course_details(course_id: int, db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == course_id).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kurs topilmadi"
        )
    
    return course


@router.get("/courses/{course_id}/feedbacks", response_model=List[FeedbackDetailResponse])
async def get_course_feedbacks(course_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kurs topilmadi"
        )
    
    feedbacks = db.query(Feedback).filter(
        Feedback.course_id == course_id
    ).offset(skip).limit(limit).all()
    
    result = []
    for feedback in feedbacks:
        student = db.query(Student).filter(Student.id == feedback.student_id).first()
        result.append(FeedbackDetailResponse(
            id=feedback.id,
            student_id=feedback.student_id,
            course_id=feedback.course_id,
            content=feedback.content,
            created_at=feedback.created_at,
            student_name=student.full_name if student else "Unknown",
            student_email=student.email if student else "Unknown",
            course_title=course.title
        ))
    
    return result


@router.get("/feedbacks", response_model=List[FeedbackDetailResponse])
async def get_all_feedbacks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    feedbacks = db.query(Feedback).offset(skip).limit(limit).all()
    
    result = []
    for feedback in feedbacks:
        student = db.query(Student).filter(Student.id == feedback.student_id).first()
        course = db.query(Course).filter(Course.id == feedback.course_id).first()
        
        result.append(FeedbackDetailResponse(
            id=feedback.id,
            student_id=feedback.student_id,
            course_id=feedback.course_id,
            content=feedback.content,
            created_at=feedback.created_at,
            student_name=student.full_name if student else "Unknown",
            student_email=student.email if student else "Unknown",
            course_title=course.title if course else "Unknown"
        ))
    
    return result
