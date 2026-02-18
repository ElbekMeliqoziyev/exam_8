from pydantic import BaseModel, field_validator
from datetime import datetime


class FeedbackCreate(BaseModel):
    course_id: int
    content: str
    
    @field_validator('content')
    @classmethod
    def validate_content(cls, v):
        if len(v.strip()) < 10:
            raise ValueError("Feedback kamida 10 belgidan iborat bo'lishi kerak")
        return v


class FeedbackResponse(BaseModel):
    id: int
    student_id: int
    course_id: int
    content: str
    created_at: datetime
    
    model_config = {
    "from_attributes": True
    }


class FeedbackDetailResponse(FeedbackResponse):
    student_name: str
    student_email: str
    course_title: str
    
    model_config = {
    "from_attributes": True
    }