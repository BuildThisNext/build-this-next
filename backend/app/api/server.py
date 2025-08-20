import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.router import api_router

logger = logging.getLogger("app.api")

app = FastAPI(
    title="Build This Next - Backend",
    description="Backend service for the Build This Next application.",
    version="0.1.0",
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: change this to the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Router
app.include_router(api_router, prefix="/api/v1")

# Health check
@app.get("/health")
def health_check():
    logger.info("Health check endpoint called")
    return {"status": "ok"}

@app.on_event("startup")
async def startup_event():
    logger.info("FastAPI application starting up")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("FastAPI application shutting down")
