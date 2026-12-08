# AI Resume Analyzer & Job Matching System

An AI-powered Resume Screening and Job Matching application that analyzes resumes against job descriptions, calculates ATS compatibility scores, identifies skill gaps, and provides actionable resume optimization suggestions.

Built using **Python, FastAPI, Streamlit, LangChain, Google Gemini, MySQL, and Docker**.

---

## Project Overview

The AI Resume Analyzer helps job seekers understand how well their resumes match specific job descriptions.

Users can upload their resumes and job descriptions, receive AI-powered analysis, evaluate their ATS compatibility, and get suggestions to improve their resumes.

The application uses a structured LLM output approach to generate consistent job matching results.

## Key Features

### 1. Resume Parsing
- Upload PDF resumes.
- Extract text from resumes.
- Automatically process resume information.
- Extract candidate details, including skills, education, experience, certifications, and projects.

### 2. AI-Powered Job Matching
- Compare resume content with job descriptions.
- Identify matching skills.
- Identify missing skills.
- Evaluate experience and education compatibility.
- Generate structured job matching analysis.

### 3. ATS Score Calculation
- Calculate ATS compatibility scores from 0–100.
- Evaluate skills, experience, education, and keywords.
- Support customizable scoring weights.
- Generate an overall match verdict.

### 4. Resume Optimization
- Identify weaknesses in the existing resume.
- Generate actionable improvement suggestions.
- Recommend relevant keywords based on the job description.
- Improve resume content while maintaining factual accuracy.

### 5. User Authentication
- User registration and login.
- JWT-based authentication.
- User-specific data management.

### 6. Registration Email Notifications
- Automatically send a welcome and registration confirmation email after successful account creation.
- Send email notifications in the background using FastAPI background tasks, so the registration response is not held up by the SMTP request.
- Deliver HTML email content with the user's full name and NexaATS branding.
- Send email through Gmail SMTP using `fastapi-mail`.

### 7. Interactive Dashboard
- Modern Streamlit interface.
- Resume analysis results.
- ATS score visualization.
- Skills match and missing skills.
- Resume optimization results.

### 8. Docker Deployment
- Containerized FastAPI backend.
- Containerized Streamlit frontend.
- MySQL database running in Docker.
- Docker Compose for multi-container orchestration.
- Persistent MySQL storage using Docker volumes.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| LLM Integration | LangChain |
| AI Model | Google Gemini |
| Database | MySQL |
| ORM | SQLAlchemy |
| Data Validation | Pydantic |
| Authentication | JWT |
| Email Delivery | Gmail SMTP with `fastapi-mail` |
| PDF Processing | PyMuPDF |
| Visualization | Plotly |
| Containerization | Docker |
| Orchestration | Docker Compose |
| API Documentation | Swagger UI |

---

## System Architecture

```text
              USER
                |
                v
       STREAMLIT FRONTEND
                |
                v
         FASTAPI BACKEND
                |
        +-------+-------+
        |               |
        v               v
   PDF PROCESSING    USER AUTH
        |               |
        v               +-------> MYSQL DATABASE
   RESUME TEXT          |
   EXTRACTION           |
        |               |
        v               v
   LANGCHAIN       GMAIL SMTP
        |
        v
    GOOGLE GEMINI
        |
        v
   JOB MATCHING
        |
        v
    ATS SCORING
        |
        v
 RESUME OPTIMIZATION
        |
        v
  ANALYSIS DASHBOARD
```

---

## Project Structure

```text
AI-Resume-Analyzer/
│
├── backend/
│   ├── main.py
│   ├── db.py
│   ├── models.py
│   ├── routes.py
│   ├── controller.py
│   ├── send_mail.py
│   ├── settings.py
│   └── requirements.txt
│
├── frontend/
│   ├── app.py
│   ├── api_client.py
│   ├── styles.py
│   ├── dashboard.py
│   ├── optimization.py
│   └── requirements.txt
│
├── docker-compose.yml
├── Dockerfile
├── Dockerfile.frontend
├── .env.example
├── .gitignore
└── README.md
```

*Adjust this structure to match your actual repository before publishing.*

---

## Installation and Setup

### Prerequisites

Install the following:

- Python 3.12+
- Docker Desktop
- Git
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Resume-Analyzer.git

cd AI-Resume-Analyzer
```

### 2. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

```env
MYSQL_ROOT_PASSWORD=your_mysql_password
MYSQL_DATABASE=ResumeAnalyzer

DB_CONNECTION=mysql+pymysql://root:your_mysql_password@mysql:3306/ResumeAnalyzer

GEMINI_API_KEY=your_gemini_api_key
SECRET_KEY=your_secret_key
MAIL_USERNAME=your_gmail_address@gmail.com
MAIL_PASSWORD=your_gmail_app_password
MAIL_FROM=your_gmail_address@gmail.com
```

Never commit your actual `.env` file or expose API keys and passwords.

### Email Configuration

The registration endpoint sends an HTML confirmation email after a user is successfully added to the database. Configure Gmail SMTP by adding the following variables to the project `.env` file:

```env
MAIL_USERNAME=your_gmail_address@gmail.com
MAIL_PASSWORD=your_gmail_app_password
MAIL_FROM=your_gmail_address@gmail.com
```

`MAIL_PASSWORD` must be a Gmail App Password, not the account's normal password. Enable two-step verification on the Gmail account, create an App Password, and use that generated password as `MAIL_PASSWORD`.

Email delivery settings are defined in `backend/send_mail.py`:

- SMTP server: `smtp.gmail.com`
- SMTP port: `587`
- STARTTLS: Enabled
- Sender name: `NexaATS | AI Resume Intelligence`
- Subject: `Registration Confirmation`

The Docker backend receives these variables through `env_file: .env`, as configured in `docker-compose.yml`. Restart the containers after changing email settings:

```bash
docker compose up -d --build backend
```

### 3. Build and Run with Docker Compose

```bash
docker compose up -d --build
```

### 4. Check Running Containers

```bash
docker compose ps
```

### 5. Access the Application

| Service | URL |
|---|---|
| Streamlit Frontend | http://localhost:8501 |
| FastAPI Backend | http://localhost:8000 |
| Swagger API Documentation | http://localhost:8000/docs |
| MySQL Database | localhost:3307 |

---

## Database Configuration

The application uses MySQL running inside a Docker container.

Database configuration:

| Parameter | Value |
|---|---|
| Database | ResumeAnalyzer |
| Username | root |
| Host from backend | mysql |
| Internal MySQL Port | 3306 |
| External MySQL Port | 3307 |

A Docker named volume is used to persist database records.

You can connect to the Docker MySQL database using MySQL Workbench:

```text
Hostname: 127.0.0.1
Port: 3307
Username: root
Database: ResumeAnalyzer
```

---

## API Endpoints

The following are the main application workflows. Refer to Swagger UI for the exact endpoint paths and request schemas.

| Feature | Description |
|---|---|
| User Registration | Register a new user and send a confirmation email in the background |
| User Login | Authenticate users |
| Resume Upload | Upload resume and job description |
| Resume Parsing | Extract structured resume information |
| Resume Analysis | Analyze resume against job description |
| ATS Optimization | Generate resume improvement suggestions |
| User Data | Retrieve candidate profile information |
| Authentication Check | Verify user authentication |

---

## ATS Score Calculation

The application evaluates resume compatibility using multiple dimensions:

- Skills Match Score
- Experience Match Score
- Education Match Score
- Keyword Match Score

The overall ATS score is calculated using configurable weights.

For example:

```text
ATS Score =
    (Skills Score × Skills Weight) +
    (Experience Score × Experience Weight) +
    (Education Score × Education Weight) +
    (Keyword Score × Keyword Weight)
```

The weights should total 1.0 (or 100%).

---

## Docker Commands

Start application:

```bash
docker compose up -d
```

Rebuild containers:

```bash
docker compose up -d --build
```

View running containers:

```bash
docker compose ps
```

View backend logs:

```bash
docker compose logs backend
```

View frontend logs:

```bash
docker compose logs frontend
```

View MySQL logs:

```bash
docker compose logs mysql
```

Stop containers:

```bash
docker compose down
```

**Note:** Avoid `docker compose down -v` unless you intentionally want to delete your database volume and its stored data.

---

## Future Enhancements

- Multiple resume comparison.
- Resume ranking for recruiters.
- Batch resume screening.
- Advanced semantic similarity matching.
- Resume version management.
- Downloadable ATS analysis reports.
- Recruiter dashboard.
- Additional LLM provider support.

---

## Learning Outcomes

This project demonstrates practical implementation of:

- Large Language Model integration.
- Prompt engineering and structured LLM outputs.
- LangChain-based AI workflows.
- REST API development using FastAPI.
- Database integration using SQLAlchemy and MySQL.
- JWT authentication.
- Interactive dashboard development.
- Docker containerization and multi-container deployment.

---

## Author

**Ravi Kumar**

AI / Machine Learning & Generative AI Enthusiast

GitHub: https://github.com/ravikeer-1703

---

## Disclaimer

This application provides AI-generated resume analysis and job matching suggestions. ATS scores are estimates and do not guarantee selection by any employer or applicant tracking system.

