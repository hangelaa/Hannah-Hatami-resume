from pydantic import BaseModel, EmailStr

class ProjectRequest(BaseModel):
    name: str
    email: EmailStr
    project_title: str
    description: str
    experience_level: str = "مبتدی"  # پیش‌فرض
