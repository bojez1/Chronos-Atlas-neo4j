# chronos-atlas/config.py
"""
Pydantic Settings management for Chronos Atlas.
"""
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """
    model_config = SettingsConfigDict(
        # FIX: Added 'extra="ignore"' to allow the model to ingest
        # all variables from .env files (like APP_ENV, API_HOST) 
        # without failing validation, even if they aren't explicitly defined below.
        extra="ignore", 
        
        # Look for environment files named .env, .env.dev, .env.prod etc.
        env_file=('.env', '.env.dev', '.env.prod'),
        # Ensure field names are case-insensitive
        env_file_encoding='utf-8',
        case_sensitive=False
    )

    # --- Application Configuration (Variables the code actually uses) ---
    APP_NAME: str = Field("Chronos Atlas API", description="Name of the application")
    API_PORT: int = Field(8000, description="Port the FastAPI server listens on")
    ENVIRONMENT: str = Field("development", description="Current execution environment (development/production)")

    # --- Neo4j Database Configuration ---
    NEO4J_URI: str = Field(..., description="Neo4j connection URI")
    NEO4J_USER: str = Field("neo4j", description="Neo4j database username")
    NEO4J_PASSWORD: str = Field(..., description="Neo4j database password")
    NEO4J_DATABASE: str = Field("neo4j", description="Neo4j database name to use")

    # --- ETL Configuration ---
    WIKIDATA_SPARQL_ENDPOINT: str = Field(
        "https://query.wikidata.org/sparql",
        description="SPARQL endpoint for Wikidata"
    )
    # --- Wikidata ETL Defaults ---
    # Root QID used as the starting point for the property-path in SPARQL
    WIKIDATA_ROOT_QID: str = Field(
        "Q1047113",
        description="Default Wikidata root QID (e.g., 'field of study' = Q1047113)"
    )
    # User-Agent used when querying the public Wikidata SPARQL endpoint. Good practice to include contact info.
    WIKIDATA_USER_AGENT: str = Field(
        "chronos-atlas/0.1 (+https://github.com/your-org/chronos-atlas)",
        description="User-Agent header for Wikidata requests"
    )
    # Batch size for paginated SPARQL requests (keeps single-request payloads small)
    WIKIDATA_BATCH_SIZE: int = Field(
        100,
        description="Number of items to request per SPARQL page"
    )
    # Delay (seconds) between successive SPARQL requests to avoid overloading the public endpoint
    WIKIDATA_REQUEST_DELAY: float = Field(
        1.0,
        description="Seconds to wait between SPARQL requests"
    )

# Instantiate settings once for the application to use
settings = Settings()