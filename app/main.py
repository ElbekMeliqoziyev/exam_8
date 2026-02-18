from fastapi import FastAPI
from app.api import admin, student, public, auth
from app.db.session import engine, Base

app = FastAPI()

Base.metadata.create_all(bind=engine) 

app.include_router(admin.router)
app.include_router(student.router)
app.include_router(public.router)
app.include_router(auth.router)


