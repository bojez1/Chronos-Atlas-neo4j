# chronos-atlas/tests/conftest.py
import pytest
import subprocess
import os
import httpx
from asyncio import sleep

# --- Configuration ---
# The base URL for the FastAPI application running in the 'api' container, 
# accessible from the host (where pytest is executed).
# We assume the API is exposed on the default port 8000 via docker-compose.
API_BASE_URL = "http://localhost:8000"

def run_make_command(target):
    """Executes a Makefile target using the host's shell."""
    try:
        # Use shell=True for simple commands like 'make'
        result = subprocess.run(['make', target], check=True, capture_output=True, text=True)
        print(f"\n--- Make Target: {target} ---\n{result.stdout}")
    except subprocess.CalledProcessError as e:
        print(f"\n--- Make Target FAILED: {target} ---\n")
        print(f"Stdout:\n{e.stdout}")
        print(f"Stderr:\n{e.stderr}")
        raise

@pytest.fixture(scope="session", autouse=True)
def setup_database_and_data():
    """
    Session-scoped fixture to set up and tear down the database environment once.
    This fixture ensures tests run against a clean, populated graph.
    """
    print("\n--- TEST SETUP STARTING ---")

    # 1. Initialize the Database (Constraints & Indexes)
    print("1. Initializing Neo4j constraints and indexes...")
    run_make_command('neo4j-init')

    # 2. Load Data (Execute the ETL process)
    print("2. Executing ETL process (make data-load)...")
    run_make_command('data-load')

    # 3. Wait for API to be ready (Crucial for high-speed testing)
    print(f"3. Waiting for API to become ready at {API_BASE_URL}/graphql...")
    max_retries = 10
    for attempt in range(max_retries):
        try:
            # We use synchronous requests here as this is a session fixture setup
            response = httpx.get(f"{API_BASE_URL}/graphql")
            if response.status_code in [200, 400]:
                print(f"API is ready after {attempt + 1} attempts.")
                break
        except httpx.ConnectError:
            print(f"Attempt {attempt + 1}/{max_retries}: API not available. Waiting 2 seconds...")
            # Use synchronous sleep for the setup phase
            os.system(f"sleep 2") 
            if attempt == max_retries - 1:
                raise ConnectionError(f"API failed to start after {max_retries} attempts.")
    
    # --- Yield control to tests ---
    yield

    # 4. Teardown: Clean up the data volume (optional but good practice)
    print("\n--- TEST TEARDOWN STARTING ---")
    print("4. Cleaning up development data volumes...")
    # Using 'clean-data' down -v target from your Makefile
    run_make_command('clean-data') 
    print("--- TEST TEARDOWN COMPLETE ---")


@pytest.fixture(scope="session")
def client():
    """Provides an asynchronous HTTP client for API testing."""
    # httpx.AsyncClient is required to test FastAPI asynchronously
    async def _client_generator():
        async with httpx.AsyncClient(base_url=API_BASE_URL) as ac:
            yield ac
    
    # Since this fixture is session-scoped, we return the generator function
    # The actual tests will await this generator.
    return _client_generator