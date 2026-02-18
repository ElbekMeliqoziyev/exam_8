from pydantic import BaseModel
from datetime import datetime


class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int


class EnrollmentResponse(BaseModel):
    id: int
    student_id: int
    course_id: int
    enrolled_at: datetime
    
    model_config = {
    "from_attributes": True
    }

class EnrollmentDetailResponse(EnrollmentResponse):
    student_name: str
    course_title: str
    
    model_config = {
    "from_attributes": True
    }