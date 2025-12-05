"""FastAPI application structure"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.lib.config import settings
from src.lib.logging_config import logger

# Import routes
from src.api.routes import chat, health, knowledge_bases, models


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting Customer Support Agent API...")
    logger.info(f"Server will run on {settings.host}:{settings.port}")
    
    # Initialize default knowledge base
    try:
        from src.services.knowledge_base_service import knowledge_base_service
        default_kb_id = knowledge_base_service.initialize_default_knowledge_base()
        logger.info(f"Default knowledge base initialized: {default_kb_id}")
    except Exception as e:
        logger.warning(f"Failed to initialize default knowledge base: {e}")
    
    yield
    # Shutdown
    logger.info("Shutting down Customer Support Agent API...")


# Create FastAPI application
app = FastAPI(
    title="Customer Support Agent API",
    description="REST API for customer support agent system with RAG capabilities",
    version="0.1.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual frontend origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(chat.router, prefix="/api/v1", tags=["chat"])
app.include_router(knowledge_bases.router, prefix="/api/v1", tags=["knowledge-bases"])
app.include_router(models.router, prefix="/api/v1", tags=["models"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Customer Support Agent API", "version": "0.1.0"}

