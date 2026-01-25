from .database import Base
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime

class ProjectRequestDB(Base):
    __tablename__ = "project_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    project_title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    experience_level = Column(String, default="مبتدی")
    created_at = Column(DateTime, default=datetime.now)  
    status = Column(String, default="pending")  