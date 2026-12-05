from fastapi import FastAPI
from backend.db import base, engine, get_db
from backend.data_tables import *
from backend.routes import task_route

base.metadata.create_all(bind = engine)

app = FastAPI( title="Resume Analyzer API", description="This is my resume analyzer application",)
app.include_router(task_route)

