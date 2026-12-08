from backend.db import base
from sqlalchemy import Column, String, Integer, Float, Boolean, ForeignKey, Text, JSON, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship




# ========================== 1. user credentials ===============================================================
class UserModel(base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    user_name = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # # Relationships
    # resume_data = relationship("UserData", back_populates="user", uselist=False, cascade="all, delete-orphan")
    # # match_scores = relationship("MatchScore", back_populates="user", cascade="all, delete-orphan")



# ============================= 2. users details: extract from resume =============================================
class UserData(base):
    __tablename__ = "user_data"

    id = Column(Integer, primary_key=True)
    # user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    technical_skills = Column(JSON, nullable=True)
    soft_skills = Column(JSON, nullable=True)
    certifications = Column(JSON, nullable=True)
    projects = Column(JSON, nullable=True)
    education = Column(JSON, nullable=True)
    experience = Column(JSON, nullable=True)
    email_id = Column(String(200), nullable=True)
    linkedin_url = Column(String(200), nullable=True)
    phone_number = Column(String(20), nullable=True)
    location = Column(Text, nullable=True)
   

    # # Relationship
    # user = relationship( "User", back_populates="user_data")





