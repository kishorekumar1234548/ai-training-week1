from fastapi import FastAPI
from app.routes import router
from app.database import create_tables

app = FastAPI(
    title="AI Chat Application API",
    description="Backend API with PostgreSQL and API Key Authentication",
    version="1.0.0"
)

app.include_router(router)


@app.on_event("startup")
def startup_event():
    create_tables()


@app.get("/")
def home():
    return {"message": "AI Chat Application API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}