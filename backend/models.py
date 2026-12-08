from pydantic import BaseModel, Field, computed_field, ConfigDict, EmailStr
from datetime import datetime as DateTime
from typing import List, Literal, Optional


#========================== Job Match Analysis Model =========================
class JobMatchAnalysis(BaseModel):
    Skills_Match : List[str] = Field(description = "list of skill that match with job description(jd)")
    Skills_Missing : List[str] = Field(description = "list fo skills that are not match with job description")
    Skills_match_score : float = Field(ge=0, le=100, description="Score of skills match with the job description")
    Experience_match_score: float = Field(ge=0, le=100,description="Score of experience match with the job description")
    Education_match_score: float = Field(ge=0, le=100,description="Score of educations match with job description")
    Keyword_match_score : float = Field(ge=0, le=100, description="Score of keywords match with the job description")
    # ATS_Score: float = Field(ge=0, le=100, description="Use calculate_ats_score function to calculate ATS_Score")
    # Verdict: Literal["Excellent Match", "Good Match", "Moderate Match", "Low Match"] = Field(description="Use calculate_ats_score function for Verdict")

    @computed_field
    def ATS_Score(self) -> float:
        return round(
            self.Skills_match_score * 0.50
            + self.Experience_match_score * 0.25
            + self.Education_match_score * 0.10
            + self.Keyword_match_score * 0.15,
            2,
        )

    @computed_field
    @property
    def Verdict(self) -> Literal["Excellent Match", "Good Match", "Moderate Match", "Low Match"]:
        if self.ATS_Score >= 80:
            return "Excellent Match"
        elif self.ATS_Score >= 65:
            return "Good Match"
        elif self.ATS_Score >= 45:
            return "Moderate Match"
        else:
            return "Low Match"


#========================== User Data Model =========================
class UserDataSchema(BaseModel):
    full_name: Optional[str] = Field(default=None, description="Full name of the candidate")
    technical_skills: List[str] = Field(default_factory=list, description="List of technical skills, programming languages, frameworks, libraries, databases and tools")
    soft_skills: List[str] = Field(default_factory=list, description="List of soft skills and interpersonal skills")
    certifications: List[str] = Field(default_factory=list, description="List of professional certifications, courses and credentials")
    projects: List[str] = Field(default_factory=list, description="List of projects with names, descriptions, technologies and achievements")
    education: List[str] = Field(default_factory=list, description="List of educational qualifications, degrees, institutions and graduation years")
    experience: List[str] = Field(default_factory=list, description="List of work experiences including company names, job titles, responsibilities and achievements")
    email_id: Optional[str] = Field(default=None, description="Candidate's email address")
    linkedin_url: Optional[str] = Field(default=None, description="Candidate's LinkedIn profile URL")
    phone_number: Optional[str] = Field(default=None, description="Candidate's contact number including country code")
    location: Optional[str]      = Field(default=None, description="Candidate's current city, state or country")



# user resigtration model for API request
class UserRegistrationSchema(BaseModel):
   full_name: str = Field(..., description="Full name of the user")
   user_name: str = Field(..., description="Username for the user")
   email: EmailStr = Field(..., description="Email address of the user")
   password: str = Field(..., description="Password for the user")



# user response model for API response22
class UserResponseSchema(BaseModel):
   model_config = ConfigDict(from_attributes=True)
   full_name: str
   user_name: str
   email: str
   is_active: bool
   created_at: DateTime
   updated_at: DateTime
   
# Login model for API request
class loginSchema(BaseModel):
    user_name: str = Field(..., description="Username of the user")
    password: str = Field(..., description="Password of the user")


# Extracting resume text and job description 
class ResumeJDSchema(BaseModel):
    resume_text: str
    job_description: str