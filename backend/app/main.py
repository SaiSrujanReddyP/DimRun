from fastapi import FastAPI, UploadFile, File, WebSocket, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import aiofiles
import logging
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict
import json

from .models import (
    RunRequest, RunResponse, RunInfo, RunStatus, 
    HealthResponse, PipelineConfig
)
from .config import settings
from .runpod_client import runpod_client
from .pipeline import PipelineRunner

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Deep Image Matching Pipeline Runner",
    description="API for running DIM pipelines on RunPod",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for run information
runs_db: Dict[str, RunInfo] = {}

# Ensure directories exist
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.results_dir).mkdir(parents=True, exist_ok=True)


# Import routes
from .routes import router

# Include routes
app.include_router(router, prefix="/api")


@app.on_event("startup")
async def startup_event():
    """Initialize connections on startup"""
    logger.info("Starting Deep Image Matching Pipeline Runner API")
    
    # Validate configuration
    from .config_validator import validate_config_on_startup
    is_valid, issues = validate_config_on_startup()
    
    if not is_valid:
        logger.warning("Configuration validation failed. Using defaults where possible.")
        logger.warning("Please check your .env file and fix the issues listed above.")
    
    logger.info(f"Upload directory: {settings.upload_dir}")
    logger.info(f"Results directory: {settings.results_dir}")
    logger.info(f"Allowed extensions: {settings.allowed_extensions}")
    logger.info(f"CORS origins: {settings.cors_origins}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down API")
    await runpod_client.disconnect()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Deep Image Matching Pipeline Runner",
        "version": "1.0.0",
        "status": "running"
    }
