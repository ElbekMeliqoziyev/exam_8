from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.student import Student
from app.schemas.student import StudentLogin
from datetime import timedelta


router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", summary="Login qilish")
async def login(
    credentials: StudentLogin,
    db: Session = Depends(get_db)
):
    
    user = db.query(Student).filter(Student.login == credentials.login).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login yoki parol noto'g'ri"
        )
    

    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Foydalanuvchi faol emas"
        )
    

    
    return {
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "login": user.login,
            "role": user.role
        }
    }
