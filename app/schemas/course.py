from pydantic import BaseModel, field_validator
from datetime import datetime

class CourseBase(BaseModel):
    title: str
    description: str | None = None
    duration_months: int
    
    @field_validator("duration_months")
    @classmethod
    def validate_duration(cls, v):
        if v <= 0:
            raise ValueError("Kurs davomiyligi 0 dan katta bo'lishi kerak")
        return v


class CourseCreate(CourseBase):
    pass


class CourseUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    duration_months: int | None = None


class CourseResponse(CourseBase):
    id: int
    created_at: datetime
    updated_at: datetime | None = None
    
    model_config = {
    "from_attributes": True
    }

class CourseDetailResponse(CourseResponse):
    student_count: int
    students: list[dict]  
    
    model_config = {
    "from_attributes": True
    }
