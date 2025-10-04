# `DOCKER_GIT_TIPS.md` (Rewritten for Neo4j)

This guide is updated to reflect the new `Makefile` targets for a Neo4j workflow.

````markdown
# Docker & Git Tips for Chronos Atlas

This guide covers essential Docker, Git, and Makefile commands for developing, testing, and maintaining Chronos Atlas with a Neo4j backend.

## 🚀 Quick Start Workflow

Always use the Makefile targets for development.

1.  **Start all services:**
    ```bash
    make up
    ```

2.  **Initialize the database:**
    ```bash
    make neo4j-init
    ```
    [cite_start]This step applies uniqueness constraints and indexes required by the application[cite: 1, 2].

3.  **Load initial data:**
    ```bash
    make data-load
    ```

4.  **Run tests:**
    ```bash
    make pytest
    ```

5.  **Run code quality checks:**
    ```bash
    make precommit
    ```

6.  **Stop all services:**
    ```bash
    make down
    ```

## 🐳 Docker Compose & Administrative Commands

These commands allow direct access to the container or core services.

| Command | Makefile Target | Purpose |
| :--- | :--- | :--- |
| `make up` / `make down` | `up`/`down` | [cite_start]Start or stop the development services[cite: 1, 2]. |
| `make logs` | `logs` | [cite_start]Follow the logs of the `api` service in real-time[cite: 1, 2]. |
| `make bash` | `bash` | [cite_start]Open an interactive BASH shell inside the `api` container for debugging[cite: 1, 2]. |
| `make neo4j-init` | `neo4j-init` | [cite_start]Apply uniqueness constraints and indexes to the Neo4j database[cite: 1, 2]. |
| `make clean-data` | `clean-data` | [cite_start]**WARNING:** Stops services and removes all persistent data volumes (database reset)[cite: 1, 2]. |
| `make scan` | `scan` | [cite_start]Scan the Docker image for vulnerabilities using Trivy[cite: 1, 2]. |

## 📝 Best Practices

* [cite_start]**Docker-First Workflow:** **Always run** all development, debugging, and management commands **inside Docker containers**[cite: 1, 2, 3].
* [cite_start]**Use Makefile shortcuts** for common tasks (like `make neo4j-init`) to ensure consistency[cite: 1, 2].
* [cite_start]**Keep your Docker images up to date** by running `make build` after changes to dependencies (`requirements.txt`) or the `Dockerfile`[cite: 1, 2].

## 🧩 Troubleshooting

* If database connection errors occur after running `make up`, wait a moment and then run `make neo4j-init` again. The API container may start faster than the DB container.
* [cite_start]If you encounter git or file permission errors, run `git config --global --add safe.directory /app` inside the container via `make bash`[cite: 2].
