from fastapi import APIRouter, Depends
from db.session import get_db
from sqlalchemy.orm import Session
from app.models.student import Student
from schemas.student import (
    StudentBase,StudentCreate,
    StudentResponse,StudentUpdate
)

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

@router.post("/students", response_model=StudentResponse)
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    student_ = Student(
        full_name = student.full_name,
        email = student.email,
        login = student.login,
        password_hash = student.password_hash,
        is_active = student.is_active
    )
    db.add(student_)
    db.commit()
    db.refresh(student_)
    return student_

from sqlalchemy import select

@router.get("/students")
def get_students(db: Session = Depends(get_db)):
    stmt = select(Student)
    students = db.execute(stmt).scalars().all()
    return students


###########next

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db import get_db
from app.models import Student, Course, Enrollment, Feedback
from app.schemas import (
    StudentCreate,
    StudentUpdate,
    StudentResponse,
    CourseCreate,
    CourseUpdate,
    CourseResponse,
    CourseDetailResponse,
    EnrollmentCreate,
    EnrollmentResponse
)

router = APIRouter(prefix="/admin", tags=["Admin"])


# ==================== STUDENT CRUD ====================

@router.post("/students", response_model=StudentResponse, 
             status_code=status.HTTP_201_CREATED,
             summary="O'quvchi qo'shish")
async def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db)
):
    existing_login = db.query(Student).filter(Student.login == student_data.login).first()
    if existing_login:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bu login band qilingan"
        )
    
  
    existing_email = db.query(Student).filter(Student.email == student_data.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bu email band qilingan"
        )
    
    
    new_student = Student(
        full_name=student_data.full_name,
        email=student_data.email,
        login=student_data.login,
        password_hash=student_data.password,
        role="student",
        is_active=True
    )
    
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    
    return new_student


@router.get("/students", response_model=List[StudentResponse], 
            summary="Barcha o'quvchilar")
async def get_all_students(
    skip: int = 0,
    limit: int = 100,
    current_admin: Student = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Barcha o'quvchilar ro'yxati (faqat admin).
    """
    students = db.query(Student).offset(skip).limit(limit).all()
    return students


@router.get("/students/{student_id}", response_model=StudentResponse, 
            summary="O'quvchi ma'lumotlari")
async def get_student(
    student_id: int,
    current_admin: Student = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Bitta o'quvchi haqida to'liq ma'lumot (faqat admin).
    """
    student = db.query(Student).filter(Student.id == student_id).first()
    
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="O'quvchi topilmadi"
        )
    
    return student


@router.put("/students/{student_id}", response_model=StudentResponse, 
            summary="O'quvchini tahrirlash")
async def update_student(
    student_id: int,
    student_data: StudentUpdate,
    current_admin: Student = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    O'quvchi ma'lumotlarini tahrirlash (faqat admin).
    """
    student = db.query(Student).filter(Student.id == student_id).first()
    
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="O'quvchi topilmadi"
        )
    
    # Ma'lumotlarni yangilash
    if student_data.full_name is not None:
        student.full_name = student_data.full_name
    
    if student_data.email is not None:
        # Email uniqueness tekshirish
        existing = db.query(Student).filter(
            Student.email == student_data.email,
            Student.id != student_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bu email band qilingan"
            )
        student.email = student_data.email
    
    if student_data.password is not None:
        student.password_hash = get_password_hash(student_data.password)
    
    if student_data.is_active is not None:
        student.is_active = student_data.is_active
    
    db.commit()
    db.refresh(student)
    
    return student


@router.delete("/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="O'quvchini o'chirish")
async def delete_student(
    student_id: int,
    current_admin: Student = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    O'quvchini o'chirish (faqat admin).
    
    O'quvchi o'chirilganda uning enrollmentlari va feedbacklari ham o'chiriladi.
    """
    student = db.query(Student).filter(Student.id == student_id).first()
    
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="O'quvchi topilmadi"
        )
    
    # Adminni o'chirish mumkin emas
    if student.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin foydalanuvchini o'chirish mumkin emas"
        )
    
    db.delete(student)
    db.commit()
    
    return None


# ==================== COURSE CRUD ====================

@router.post("/courses", response_model=CourseResponse, 
             status_code=status.HTTP_201_CREATED,
             summary="Kurs yaratish")
async def create_course(
    course_data: CourseCreate,
    current_admin: Student = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Yangi kurs yaratish (faqat admin).
    """
    new_course = Course(
        title=course_data.title,
        description=course_data.description,
        duration_months=course_data.duration_months
    )
    
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    
    return new_course


@router.get("/courses", response_model=List[CourseResponse], 
            summary="Barcha kurslar")
async def get_all_courses_admin(
    skip: int = 0,
    limit: int = 100,
    current_admin: Student = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Barcha kurslar ro'yxati (faqat admin).
    """
    courses = db.query(Course).offset(skip).limit(limit).all()
    return courses


@router.get("/courses/{course_id}", response_model=CourseDetailResponse, 
            summary="Kurs tafsilotlari")
async def get_course_details_admin(
    course_id: int,
    current_admin: Student = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Kurs haqida to'liq ma'lumot - nechta o'quvchi, kimlar o'qiyapti (faqat admin).
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kurs topilmadi"
        )
    
    # Enrollmentlarni topish
    enrollments = db.query(Enrollment).filter(Enrollment.course_id == course_id).all()
    
    # O'quvchilarni topish
    students_list = []
    for enrollment in enrollments:
        student = db.query(Student).filter(Student.id == enrollment.student_id).first()
        if student:
            students_list.append({
                "id": student.id,
                "full_name": student.full_name,
                "email": student.email,
                "enrolled_at": enrollment.enrolled_at
            })
    
    return CourseDetailResponse(
        id=course.id,
        title=course.title,
        description=course.description,
        duration_months=course.duration_months,
        created_at=course.created_at,
        updated_at=course.updated_at,
        student_count=len(students_list),
        students=students_list
    )


@router.put("/courses/{course_id}", response_model=CourseResponse, 
            summary="Kursni tahrirlash")
async def update_course(
    course_id: int,
    course_data: CourseUpdate,
    current_admin: Student = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Kurs ma'lumotlarini tahrirlash (faqat admin).
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kurs topilmadi"
        )
    
    # Ma'lumotlarni yangilash
    if course_data.title is not None:
        course.title = course_data.title
    
    if course_data.description is not None:
        course.description = course_data.description
    
    if course_data.duration_months is not None:
        course.duration_months = course_data.duration_months
    
    db.commit()
    db.refresh(course)
    
    return course


@router.delete("/courses/{course_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Kursni o'chirish")
async def delete_course(
    course_id: int,
    current_admin: Student = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Kursni o'chirish (faqat admin).
    
    Kurs o'chirilganda uning enrollmentlari va feedbacklari ham o'chiriladi.
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kurs topilmadi"
        )
    
    db.delete(course)
    db.commit()
    
    return None


# ==================== ENROLLMENT ====================

@router.post("/enrollments", response_model=EnrollmentResponse, 
             status_code=status.HTTP_201_CREATED,
             summary="O'quvchini kursga biriktirish")
async def enroll_student(
    enrollment_data: EnrollmentCreate,
    current_admin: Student = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    O'quvchini kursga biriktirish (faqat admin).
    """
    # O'quvchini tekshirish
    student = db.query(Student).filter(Student.id == enrollment_data.student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="O'quvchi topilmadi"
        )
    
    # Kursni tekshirish
    course = db.query(Course).filter(Course.id == enrollment_data.course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kurs topilmadi"
        )
    
    # Allaqachon biriktirilganmi tekshirish
    existing = db.query(Enrollment).filter(
        Enrollment.student_id == enrollment_data.student_id,
        Enrollment.course_id == enrollment_data.course_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O'quvchi allaqachon bu kursga biriktirilgan"
        )
    
    # Yangi enrollment yaratish
    new_enrollment = Enrollment(
        student_id=enrollment_data.student_id,
        course_id=enrollment_data.course_id
    )
    
    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)
    
    return new_enrollment


@router.delete("/enrollments/{enrollment_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="O'quvchini kursdan chiqarish")
async def unenroll_student(
    enrollment_id: int,
    current_admin: Student = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    O'quvchini kursdan chiqarish (faqat admin).
    """
    enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment topilmadi"
        )
    
    db.delete(enrollment)
    db.commit()
    
    return None
