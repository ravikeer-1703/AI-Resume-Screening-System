from fastapi import APIRouter, Depends, status, Request, Header, UploadFile, File, HTTPException, BackgroundTasks
from pathlib import Path
from sqlalchemy.orm import Session
from backend import controller
from backend.db import get_db
from backend.models import UserResponseSchema, UserRegistrationSchema, loginSchema, ResumeJDSchema, JobMatchAnalysis
from backend.helper_functions import is_auth_func
from backend.data_tables import UserModel


task_route = APIRouter(prefix="/resume_screening")



@task_route.get("/", status_code=status.HTTP_200_OK)
def home_page():
    return controller.home_page()


# user registration route to register a new user in the database
@task_route.post("/registration", response_model=UserResponseSchema, status_code = status.HTTP_201_CREATED)
async def registration(body: UserRegistrationSchema,bg_task:BackgroundTasks, db: Session = Depends(get_db)):
    return await controller.user_registration(body, bg_task, db)


# ================= login route to authenticate a user and return a JWT token ===============
@task_route.post("/login", status_code = status.HTTP_200_OK)
def login(body: loginSchema, db: Session = Depends(get_db)):
    return controller.login_user(body, db)


# ================= is_authenticated route to check if the user is authenticated using JWT token ===============================
@task_route.get("/is_auth", status_code = status.HTTP_200_OK, response_model=UserResponseSchema)
def is_auth(request: Request, db: Session = Depends(get_db), header: str = Header(None)):
    return controller.is_authenticated(request, db, header)


# ================ upload resume and job description route to upload a resume and job description file =====================
@task_route.post("/upload_documents", status_code=status.HTTP_200_OK)
def upload_documents(
    resume: UploadFile = File(...),
    jd_file: UploadFile = File(...),
    user: UserModel = Depends(is_auth_func),
    db: Session = Depends(get_db)
    ):

    return controller.upload_resume_and_jd(resume, jd_file,  db)


# ====================== Resume parsing and saving data to mysql database ===========================================
@task_route.post("/resume_parsing", status_code = status.HTTP_201_CREATED)
def user_data_from_resume(body: ResumeJDSchema, db:Session=Depends(get_db), user: UserModel = Depends(is_auth_func)):
    return controller.get_user_data_from_resume(body.resume_text, db)


# ========================= Calculating resume score =============================================
@task_route.post("/resume_analyzer", status_code = status.HTTP_200_OK)
def resume_scores(body: ResumeJDSchema, db:Session=Depends(get_db), user: UserModel = Depends(is_auth_func)):
    return controller.analyze_resume_with_jd(body, db)


# ======================== resume suggestion route ====================================================
@task_route.post("/ats_optimization", status_code = status.HTTP_200_OK)
def resume_suggetions(body: ResumeJDSchema, match_analysis: JobMatchAnalysis, db:Session = Depends(get_db), user: UserModel = Depends(is_auth_func)):
    try:
        return controller.resume_suggestions(body, db, match_analysis)
    
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))