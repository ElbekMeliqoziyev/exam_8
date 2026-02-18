from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models import Student, Enrollment, Course, Feedback
from app.schemas import (
    StudentResponse,
    CourseResponse,
    FeedbackCreate,
    FeedbackResponse,
    FeedbackDetailResponse
)
from app.utils.dependencies import get_current_active_student

router = APIRouter(prefix="/student", tags=["Student"])


@router.get("/me", response_model=StudentResponse, summary="Mening ma'lumotlarim")
async def get_my_profile(
    current_user: Student = Depends(get_current_active_student)
):
    """
    Joriy foydalanuvchining profilini ko'rish.
    """
    return current_user


@router.get("/my-courses", response_model=List[CourseResponse], summary="Mening kurslarim")
async def get_my_courses(
    current_user: Student = Depends(get_current_active_student),
    db: Session = Depends(get_db)
):
    """
    O'quvchining biriktirilgan kurslarini ko'rish.
    """
    # Enrollment orqali kurslarni topish
    enrollments = db.query(Enrollment).filter(
        Enrollment.student_id == current_user.id
    ).all()
    
    course_ids = [enrollment.course_id for enrollment in enrollments]
    
    courses = db.query(Course).filter(Course.id.in_(course_ids)).all()
    
    return courses


@router.post("/feedbacks", response_model=FeedbackResponse, 
             status_code=status.HTTP_201_CREATED,
             summary="Feedback qoldirish")
async def create_feedback(
    feedback_data: FeedbackCreate,
    current_user: Student = Depends(get_current_active_student),
    db: Session = Depends(get_db)
):
    """
    O'quvchi o'zi o'qiyotgan kursga feedback qoldirish.
    
    Faqat o'zi biriktirilgan kurslarga feedback berish mumkin.
    """
    # Kursni tekshirish
    course = db.query(Course).filter(Course.id == feedback_data.course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kurs topilmadi"
        )
    
    # O'quvchi bu kursda o'qiyaptimi tekshirish
    enrollment = db.query(Enrollment).filter(
        Enrollment.student_id == current_user.id,
        Enrollment.course_id == feedback_data.course_id
    ).first()
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Siz bu kursda o'qimaysiz, shuning uchun feedback qoldirolmaysiz"
        )
    
    # Feedback yaratish
    new_feedback = Feedback(
        student_id=current_user.id,
        course_id=feedback_data.course_id,
        content=feedback_data.content
    )
    
    db.add(new_feedback)
    db.commit()
    db.refresh(new_feedback)
    
    return new_feedback


@router.get("/my-feedbacks", response_model=List[FeedbackDetailResponse], 
            summary="Mening feedbacklarim")
async def get_my_feedbacks(
    current_user: Student = Depends(get_current_active_student),
    db: Session = Depends(get_db)
):
    """
    O'quvchining barcha feedbacklarini ko'rish.
    """
    feedbacks = db.query(Feedback).filter(
        Feedback.student_id == current_user.id
    ).all()
    
    result = []
    for feedback in feedbacks:
        course = db.query(Course).filter(Course.id == feedback.course_id).first()
        
        result.append(FeedbackDetailResponse(
            id=feedback.id,
            student_id=feedback.student_id,
            course_id=feedback.course_id,
            content=feedback.content,
            created_at=feedback.created_at,
            student_name=current_user.full_name,
            student_email=current_user.email,
            course_title=course.title if course else "Unknown"
        ))
    
    return result


@router.delete("/feedbacks/{feedback_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Feedbackni o'chirish")
async def delete_my_feedback(
    feedback_id: int,
    current_user: Student = Depends(get_current_active_student),
    db: Session = Depends(get_db)
):
    """
    O'z feedbackini o'chirish.
    """
    feedback = db.query(Feedback).filter(
        Feedback.id == feedback_id,
        Feedback.student_id == current_user.id
    ).first()
    
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback topilmadi yoki sizga tegishli emas"
        )
    
    db.delete(feedback)
    db.commit()
    
    return None
