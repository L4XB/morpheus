from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.security import OAuth2PasswordRequestForm
import os
from app.routers import auth, dreams, persons, ai, audio
from app.database import engine, Base
from app.config import settings

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Morpheus Dream Backend",
    description="A comprehensive API for dream management, person profiles, and AI-powered dream visualization",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create upload directory if it doesn't exist
os.makedirs(settings.upload_folder, exist_ok=True)

# Mount static files for uploads and generated images
if os.path.exists(settings.upload_folder):
    app.mount("/uploads", StaticFiles(directory=settings.upload_folder), name="uploads")

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(dreams.router, prefix="/dreams", tags=["dreams"])
app.include_router(persons.router, prefix="/persons", tags=["persons"])
app.include_router(ai.router, prefix="/ai", tags=["ai"])
app.include_router(audio.router, prefix="/audio", tags=["audio"])

@app.get("/")
def read_root():
    return {
        "message": "Welcome to Morpheus Dream Backend",
        "version": "1.0.0",
        "documentation": "/docs",
        "features": [
            "Dream management and storage",
            "Person profile creation with detailed characteristics",
            "AI-powered dream image generation",
            "Dream analysis and interpretation",
            "Symbol library and pattern recognition",
            "User authentication and authorization"
        ]
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "morpheus-dream-backend"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
