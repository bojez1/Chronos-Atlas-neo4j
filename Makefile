# ==============================================================================
# Chronos Atlas: Makefile - The Definitive FastAPI/Neo4j Command Hub
# ==============================================================================

# --- Configuration & Environment ---
COMPOSE_DEV = docker compose -f docker-compose.dev.yml --env-file .env.dev
COMPOSE_PROD = docker compose -f docker-compose.prod.yml --env-file .env.prod
DOCKER_API_EXEC = $(COMPOSE_DEV) exec api

.PHONY: help up up-prod down down-prod build logs precommit bash neo4j-init admin-cli clean-data mkdocs git-hooks git-clean scan data-load neo4j-up run-dev

# --- 0. Help (Default Target) ---
help: ## Show this help message.
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-25s\033[0m %s\n", $$1, $$2}'

# --- 1. Core Service Management ---
up: ## Start DEVELOPMENT services (FastAPI/Neo4j). Requires .env.dev.
	@echo "Starting DEV services (FastAPI & Neo4j)..."
	$(COMPOSE_DEV) up --build -d

neo4j-up: ## Alias for starting only the Neo4j database service in dev.
	@echo "Starting only the Neo4j database (db service)..."
	$(COMPOSE_DEV) up -d db

run-dev: ## Alias for starting only the API service in dev.
	@echo "Starting only the API service..."
	$(COMPOSE_DEV) up -d api

up-prod: ## Start PRODUCTION services. Requires a SECURE .env.prod file.
	@echo "Starting PROD services (Gunicorn & Neo4j)..."
	$(COMPOSE_PROD) up -d

down: ## Stop and remove DEVELOPMENT containers (keeps persistent volumes/data).
	@echo "Stopping DEV services..."
	$(COMPOSE_DEV) down

down-prod: ## Stop and remove PRODUCTION containers (keeps persistent volumes/data).
	@echo "Stopping PROD services..."
	$(COMPOSE_PROD) down

build: ## Force-rebuild DEVELOPMENT Docker images.
	@echo "Rebuilding API and DB DEV images..."
	$(COMPOSE_DEV) build

logs: ## Follow the logs of the DEVELOPMENT API container in real-time.
	@echo "Streaming DEV API logs. Press Ctrl+C to exit."
	$(COMPOSE_DEV) logs -f api

# --- 2. Database & Administrative Operations (Neo4j) ---
neo4j-init: ## Apply uniqueness constraints and indexes to the DEV Neo4j database.
	@echo "Applying Neo4j constraints and indexes..."
	$(DOCKER_API_EXEC) python /app/scripts/main_cli.py setup_database

clean-data: ## Stops DEV services and removes all DEV data volumes (fresh DB reset).
	@echo "Wiping DEV volumes and resetting database. RUN 'make neo4j-init' after this."
	$(COMPOSE_DEV) down -v

bash: ## Open an interactive BASH shell inside the DEV API container for debugging.
	@echo "Entering DEV API container BASH shell..."
	$(DOCKER_API_EXEC) bash

LIMIT ?= 500

data-load: ## Execute the full ETL/Seeding process in the DEV environment using the Python CLI.
	@echo "Executing ETL/Data Seeding..."
    # FIX: Call main_cli.py's load_data command instead of the old load_data.sh
	$(DOCKER_API_EXEC) python /app/scripts/main_cli.py load_data --limit $(LIMIT)

admin-cli: ## Execute a custom Python administrative command/script in DEV.
	@echo "Executing custom admin command..."
	$(DOCKER_API_EXEC) python /app/scripts/main_cli.py custom_action --name default

# --- 3. Testing, Quality, & Documentation ---
pytest: ## Run the full Pytest test suite in DEV.
	@echo "Running Pytest suite..."
	$(DOCKER_API_EXEC) pytest

precommit: ## Run all pre-commit hooks (Black, isort, Flake8) for code quality in DEV.
	@echo "Running code quality checks (pre-commit)..."
	$(DOCKER_API_EXEC) pre-commit run --all-files

scan: ## Scan the DEVELOPMENT API image for vulnerabilities using Trivy.
	@echo "Building API image for scanning..."
	$(COMPOSE_DEV) build api
	@echo "Scanning Chronos Atlas API image for vulnerabilities..."
	@IMAGE_ID=$$(docker compose -f docker-compose.dev.yml images -q api)
	docker run --rm -v $$(pwd):/data aquasec/trivy:0.51.1 image $$IMAGE_ID

mkdocs: ## Serve the project documentation site (access at http://127.0.0.1:8000).
	@echo "Serving MkDocs documentation. Access at http://127.0.0.1:8000"
	$(DOCKER_API_EXEC) mkdocs serve --dev-addr 0.0.0.0:8000

# --- 4. Source Control & Setup ---
git-hooks: ## Install pre-commit hooks locally to automate checks before committing.
	@echo "Installing pre-commit hooks locally..."
	pre-commit install

git-clean: ## Remove untracked files and directories from the repository. USE WITH CAUTION.
	@echo "WARNING: Cleaning untracked files and directories..."
	git clean -f -d
