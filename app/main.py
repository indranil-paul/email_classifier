"""
@description: This FastAPI application provides an endpoint to classify emails using a pre-trained model.
It logs every prediction to an SQLite database for tracking and analysis.
@version: 1.0
@dependencies:
    - fastapi
    - sqlalchemy
    - uvicorn
    - transformers
    - torch
@usage:
    Payload: { "subject": <string> }
    Response: { "category": <string> }
"""

from app.shared import config
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.api import router as api_router

# Initialize FastAPI app
application = FastAPI(title=config.API_TITLE, version=config.VERSION, description=config.API_DESCRIPTION)
version = config.VERSION.split(".")[0]

# Include middleware for CORS
application.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
application.include_router(api_router, prefix=f"/api/v{version}", tags=["Email Classification"])
