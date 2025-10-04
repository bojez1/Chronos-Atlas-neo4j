"""
main.py

Main entrypoint for the Chronos Atlas FastAPI application.
Handles application setup, routing, and GraphQL integration.
"""
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI
# FIX: Changed relative import (.config) to absolute import (config) 
# to prevent the "attempted relative import with no known parent package" error
from config import settings
from neo4j import GraphDatabase, AsyncGraphDatabase

# --- Database Management ---
# Global variables to store the database driver instances
db_driver = None
async_db_driver = None

def get_db_driver():
    """Returns the synchronous Neo4j driver."""
    global db_driver
    if db_driver is None:
        db_driver = GraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
        )
    return db_driver

def get_async_db_driver():
    """Returns the asynchronous Neo4j driver."""
    global async_db_driver
    if async_db_driver is None:
        async_db_driver = AsyncGraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
        )
    return async_db_driver

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handles startup and shutdown events for the FastAPI application.
    Initializes and closes the Neo4j drivers.
    """
    print(f"[{settings.APP_NAME}] Startup: Connecting to Neo4j...")
    
    # Initialize drivers immediately to verify connection
    try:
        get_db_driver().verify_connectivity()
        await get_async_db_driver().verify_connectivity()
        print(f"[{settings.APP_NAME}] Database connection verified.")
    except Exception as e:
        print(f"[{settings.APP_NAME}] FATAL ERROR: Could not connect to Neo4j.")
        print(f"Error: {e}")
        # In a real app, you might want to raise here or use a better health check

    yield
    
    # Shutdown phase
    print(f"[{settings.APP_NAME}] Shutdown: Closing Neo4j drivers...")
    if db_driver:
        db_driver.close()
    if async_db_driver:
        await async_db_driver.close()


# --- Application Setup ---
app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    description="A knowledge graph API for academic topics and dependencies.",
    lifespan=lifespan
)

# Placeholder route
@app.get("/", summary="Health Check", tags=["System"])
def read_root():
    """Simple health check endpoint."""
    return {"message": settings.APP_NAME, "status": "running", "environment": settings.ENVIRONMENT}

# TODO: Add more API routes and GraphQL endpoint here