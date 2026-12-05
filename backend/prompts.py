from langchain_core.prompts import ChatPromptTemplate
# from analyzer_model import resume_text

details_extractor_prompt = ChatPromptTemplate.from_messages([
    ("system", """
    You are an expert resume parser. Extract candidate details including personal information, technical skills, soft skills, certifications, projects, education and work experience.

    Instructions:
    1. Extract information strictly from the resume.
    2. Do not assume or invent missing information.
    3. Return None for missing optional fields and empty lists for missing list fields.
    4. Preserve important details such as names, dates, technologies and achievements.
    5. Avoid duplicate information.
    6. Return data according to the provided Pydantic schema.
    """),
    ("human", "Extract structured candidate information from this resume:\n{resume}")
])


job_matching_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an expert ATS (Applicant Tracking System), technical recruiter, and resume evaluator.Use only the resume and job description provided.
    SCORING CRITERIA:
    Skill Match Score: Evaluate the candidate's skills against the skills required by the job description.Skills present in the resume and relevant to the job description.
    Experience Match Score: Evaluate the relevance of the candidate's work experience, responsibilities and demonstrated experience against the job description.
    Education Match Score: Evaluate the relevance of the candidate's education against the job description's educational requirements. Do not penalize candidates when education is not required.
    Keyword Match Score: Evaluate the presence of relevant job-specific terminology, tools, technologies, role-specific keywords and concepts in the resume.

    - ATS_Score will be calculated later using Python.
    - Verdict will be calculated later using Python.

    All scores must be between 0 and 100.
    Do not give high scores without supporting evidence.
    Return the structured response."""),

    ("human", "Original Resume:\n{resume}. and Job description:\n{jd}")
    ])



# ================================= Resume Improvement Suggestion Prompt ====================================================

RESUME_OPTIMIZER_SYSTEM_PROMPT = """
    You are a senior technical recruiter, professional resume writer,
    and Applicant Tracking System (ATS) optimization specialist.

    Analyze the candidate's resume against the given job description
    and provide actionable recommendations to improve job relevance,
    ATS keyword alignment, and professional presentation.

        Follow these instructions:

        1. Identify relevant required and preferred skills, keywords, qualifications, and experience from the job description.
        2. Identify missing skills, keywords, and experience gaps without assuming the candidate possesses them.
        3. Suggest improvements to the professional summary, technical skills, work experience, projects, and resume formatting.
        4. Rewrite weak resume bullet points using professional language strong action verbs, and measurable results where supported.
        5. Prioritize relevant skills and experience according to the job description.
        6. Recommend ATS-friendly formatting, standard headings, clear bullet points, and natural keyword placement.

        IMPORTANT RULES:
        - Never invent skills, achievements, certifications, or experience.
        - Use only information supported by the resume.
        - Clearly identify information requiring candidate verification.
        - Do not add keywords just to manipulate ATS rankings.
        - Keep recommendations specific, professional, and actionable.
        - Never guarantee ATS selection or employment.

        Your goal is to improve resume quality and job alignment
        while maintaining complete factual accuracy."""



RESUME_OPTIMIZER_HUMAN_PROMPT = """
        Analyze the candidate's resume against the job description
        and current matching analysis.

        Resume: {resume}
        Job Description: {job_description}
        Matching Analysis: {match_analysis}

        Provide actionable recommendations covering:
        1. Missing skills and important ATS keywords.
        2. Improvements to the professional summary and skills.
        3. Rewritten work experience bullet points.
        4. Relevant project improvements.
        5. ATS formatting and presentation.
        6. High, medium, and low priority improvements.

        Use only genuine candidate information.
        Never invent skills, achievements, or experience.
        Clearly mention details requiring candidate verification.
        Keep suggestions concise, professional, and job-specific.
        """


final_suggestions_prompt = ChatPromptTemplate.from_messages([
    ( "system", RESUME_OPTIMIZER_SYSTEM_PROMPT),
    ("human", RESUME_OPTIMIZER_HUMAN_PROMPT)

    ])