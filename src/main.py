from fastapi import FastAPI
from src.database import engine
from src.models import Base
from src.routers import auth, citizens, admins

# 🏗️ Generate SQLite structural layout tables automatically on application launch
Base.metadata.create_all(bind=engine)

# Initialize production-style base application metadata configurations
app = FastAPI(
    title="CyberSakhi Incident Management API",
    description="Enterprise REST API engine built for secure validation and incident logging pipeline management.",
    version="1.0.0"
)

# --- Active Route Mapping Pipelines ---
app.include_router(auth.router)
app.include_router(citizens.router)
app.include_router(admins.router)

@app.get("/", tags=["Root Operations"])
def read_system_status():
    """Simple status check route ensuring application engine operational stability."""
    return {
        "status": "Healthy",
        "system": "CyberSakhi Core Backend Engine",
        "environment": "Local Development (SQLite Data Engine)"
    }