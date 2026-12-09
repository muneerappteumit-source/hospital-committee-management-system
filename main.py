from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from routers.auth import router as auth_router
from routers.members import router as members_router
from routers.reference import router as reference_router
from routers.reports import router as reports_router

PROJECT_ROOT = Path(__file__).resolve().parent

UPLOAD_DIR = PROJECT_ROOT / "uploads"
PROFILE_PICTURE_DIR = UPLOAD_DIR / "profile_pictures"

PROFILE_PICTURE_DIR.mkdir(
    parents=True,
    exist_ok=True
)


app = FastAPI(
    title="Hospital Committee Management System",
    description="A web application to manage hospital committee members.",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.mount(
    "/uploads/profile_pictures",
    StaticFiles(directory=str(PROFILE_PICTURE_DIR)),
    name="profile_pictures"
)


# Register API routers.
app.include_router(auth_router)
app.include_router(members_router)
app.include_router(reference_router)
app.include_router(reports_router)

@app.get("/")
def root():
    return {
        "message": "Hospital Committee Management System API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
