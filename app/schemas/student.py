from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime


class StudentBase(BaseModel):
    full_name: str
    email: EmailStr
    login: str
    
    @field_validator('login')
    @classmethod
    def validate_login(cls, v):
        if len(v) < 3:
            raise ValueError('Login kamida 3 belgidan iborat bo\'lishi kerak')
        return v


class StudentCreate(StudentBase):
    password: str
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Parol kamida 6 belgidan iborat bo\'lishi kerak')
        return v

class StudentUpdate(BaseModel):
    full_name: str | None = None
    email: EmailStr | None = None
    password: str | None = None
    is_active: bool | None = None



class StudentResponse(StudentBase):
    id: int
    role: str
    is_active: bool
    created_at: datetime
    
    model_config = {
    "from_attributes": True
    }


class StudentLogin(BaseModel):
    login: str
    password: str
