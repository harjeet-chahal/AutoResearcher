from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from app.routers import health, research
from app.config.settings import settings
from app.utils.logging import setup_logging
import logging
import os

# Setup JSON logging
setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="AutoResearcher API")

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error", "error": str(exc)}
    )

# Security: Trusted Host
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"] # In production, restrict to specific domains
)

# Ensure static dir exists
static_dir = os.path.join(os.getcwd(), "app", "static")
os.makedirs(static_dir, exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Include Routers
app.include_router(health.router)
app.include_router(research.router, prefix="/api/v1/research", tags=["Research"])


# Configure CORS
origins = [
    "http://localhost:3000",
    settings.NEXT_PUBLIC_API_URL or "*",  # Add other trusted origins
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")

@app.get("/")
async def root():
    return {"message": "Welcome to AutoResearcher API"}

