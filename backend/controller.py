from fastapi import Depends, HTTPException, status, Request, Header, UploadFile, File, BackgroundTasks
from pathlib import Path
from sqlalchemy.orm import Session
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from backend.models import JobMatchAnalysis, UserDataSchema, UserRegistrationSchema, loginSchema, ResumeJDSchema
from backend.prompts import *
from backend.data_tables import UserData, UserModel
from backend.settings import settings
from datetime import datetime, timedelta, timezone
from langchain_community.document_loaders import PyMuPDFLoader
from tempfile import TemporaryDirectory
from backend.send_mail import send_mail

from dotenv import load_dotenv
load_dotenv()


# ======================== jwt token depencencies and functions =======================================================
from pwdlib import PasswordHash
import jwt
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError

hashpassword = PasswordHash.recommended()
def get_hash_password(password: str) -> str:
    return hashpassword.hash(password)

def verify_password(plain_password, hashed_password):
    return hashpassword.verify(plain_password, hashed_password)


# ============================= Loading LLM model ===============================================================
llm_model = ChatGoogleGenerativeAI(model = "gemini-3.5-flash-lite", temperature=0.3, streaming=True)



# ================================= Home page route =================================================
def home_page():
    return {"message": "Resume Analyzer API is running"}



# ================= user registration function to register a new user in the database ==================
async def user_registration(body: UserRegistrationSchema, bg_task:BackgroundTasks, db: Session):
    try:
        existing_user = db.query(UserModel).filter(UserModel.user_name == body.user_name).first()
        if existing_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User with this username already exists.")
        
        # Check if the user already exists in the database
        existing_user = db.query(UserModel).filter(UserModel.email == body.email).first()
        if existing_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User with this email already exists.")

        # If not exists, create a new user instance
        hashed_password=get_hash_password(body.password)
        new_user = UserModel(
            full_name=body.full_name,
            user_name=body.user_name,
            email=body.email,
            hashed_password=hashed_password  # In a real application, hash the password before storing
        )

        # Add the new user to the database
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        bg_task.add_task(send_mail, [new_user.email], new_user.full_name)
        return new_user

    except Exception as e:
        # db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = str(e))



# Login function to authenticate a user and return a JWT token ======================================================================
def login_user(body:loginSchema, db: Session):
    try:
        expired_time = datetime.now() + timedelta(minutes=settings.EXPIRE_TIME)

        # Check if the user exists in the database
        user = db.query(UserModel).filter(UserModel.user_name == body.user_name).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

        # Verify the password
        if not verify_password(body.password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials.")

        # Generate JWT token
        token_data = {"sub": user.user_name, "exp": expired_time.timestamp()}
        token = jwt.encode(token_data, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

        return {"Token": token}

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = str(e))



# token send ============================================
def is_authenticated(request: Request, db: Session, header: str):
    try:
        token = request.headers.get("header")
        if not token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token not found.")
        # Decode the JWT token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username = payload.get("sub")
        
        # Check if the user exists in the database
        user = db.query(UserModel).filter(UserModel.user_name == username).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
        return user
    
    except ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired.")

    except InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token is invalid.")




# ============================= upload resume and job description function ============================================
def upload_resume_and_jd(resume: UploadFile, jd_file: UploadFile, db: Session):
    try:
          # 1. Validate file extensions
          resume_path = Path(resume.filename).suffix.lower()
          jd_text = Path(jd_file.filename).suffix.lower()
  
          if resume_path != ".pdf":
              raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Resume must be a PDF file.")
  
          if jd_text != ".txt":
              raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="JD must be a TXT file.")
  
          # 2. Read files
          resume_content = resume.file.read()
          jd_content = jd_file.file.read()
  
          if not resume_content or not jd_content.strip():
              raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Resume or JD is empty.")

        # 3. Extract resume text
          with TemporaryDirectory() as temp_dir:
            resume_path = Path(temp_dir) / "resume.pdf"
            # Write PDF bytes into temporary PDF file
            resume_path.write_bytes(resume_content)
            loader = PyMuPDFLoader(str(resume_path))
            documents = loader.load()
            
          resume_content = "\n".join(doc.page_content for doc in documents)

           # Extract JD text
          jd_content = jd_content.decode("utf-8-sig")

          resume_jd_text = ResumeJDSchema(resume_text=resume_content, job_description=jd_content)

          return resume_jd_text.model_dump()
    
    except HTTPException:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid file format or empty content.")
  
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
  




# =============================  Extract user data from resume and store in database ===========================================
def get_user_data_from_resume(body:ResumeJDSchema, db:Session):
    try:
        structured_llm = llm_model.with_structured_output(UserDataSchema)
        parser_chain = details_extractor_prompt | structured_llm

        input_variables = {"resume": body}
        output_result = parser_chain.invoke(input_variables)

        user_data = output_result.model_dump()
        new_user_data = UserData(
                            full_name = user_data.get("full_name"),
                            technical_skills = user_data.get("technical_skills"),
                            soft_skills = user_data.get("soft_skills"),
                            certifications = user_data.get("certifications"),
                            projects = user_data.get("projects"),
                            education = user_data.get("education"),
                            experience = user_data.get("experience"),
                            email_id = user_data.get("email_id"),
                            linkedin_url = user_data.get("linkedin_url"),
                            phone_number = user_data.get("phone_number"),
                            location = user_data.get("location"))

        db.add(new_user_data)
        db.commit()
        db.refresh(new_user_data)   
        return new_user_data

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))



# ========================== Analyze resume with job description and return match scores ===================================
def analyze_resume_with_jd(body: ResumeJDSchema, db:Session):
    try:
        structured_llm = llm_model.with_structured_output(JobMatchAnalysis)
        job_match_chain = job_matching_prompt | structured_llm

        input_data = {"resume": body.resume_text, "jd": body.job_description}
        job_matching_result = job_match_chain.invoke(input_data)

        resume_score = job_matching_result.model_dump()

        return resume_score
    
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))   




# ============================== Suggestion chain on the basis of resume, jd and resume scores =======================================
def resume_suggestions(body: ResumeJDSchema, db: Session, match_analysis: JobMatchAnalysis):
    try:
        chain = final_suggestions_prompt | llm_model | StrOutputParser()
        input_variables = {"resume": body.resume_text, "job_description": body.job_description, "match_analysis": JobMatchAnalysis}
        output_result = chain.invoke(input_variables)

        return output_result

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
