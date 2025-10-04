# 3\. 🗺️ EXECUTION ROADMAP: Implementation Plan (FastAPI/Neo4j)

## Phase 0: Foundation & Environment Setup (Status: ✅ Complete)

| Step | Task | Tools & Concepts | Success Criteria |
| :--- | :--- | :--- | :--- |
| **0.1** | **Create Docker Environment** | `docker-compose.yml` (for **Neo4j** and Python service) | `make up` brings up both containers. |
| **0.2** | **Project Structure & Dependencies** | `requirements.txt` (FastAPI, Strawberry, **neo4j-driver**, SPARQLWrapper) | All Python libraries are installed. |
| **0.3** | **Define Graph Model** | Python data classes representing Nodes. | The structure for `:Agent`, `:Work`, and `:Concept` is defined. |
| **0.4** | **Database Initialization** | Script to apply **uniqueness constraints and indexes**. | Running `make neo4j-init` successfully prepares the database. |

## Phase 1: MVP Timeline & Data Load (Status: ⚪️ Pending)

| Step | Task | Tools & Concepts | Success Criteria |
| :--- | :--- | :--- | :--- |
| **1.1** | **Implement ETL Logic** | Python scripts using Cypher's **`MERGE`** for idempotency. | The ETL script successfully loads 1,000+ nodes and relationships. |
| **1.2** | **Execute Initial Data Load** | **`make data-load`** target. | The script runs end-to-end without errors and populates the graph. |
| **1.3** | **Implement Timeline Resolver** | FastAPI/Strawberry resolver for `timelineFigures`. | A query can fetch a list of `:Agent` nodes, ordered and filtered. |
| **1.4** | **Implement Detail Resolver** | FastAPI/Strawberry resolver for `figureDetail`. | A query can fetch a single figure and its direct relationships. |

## Phase 2: Knowledge Roadmap Logic (Status: ⚪️ Pending)

| Step | Task | Tools & Concepts | Success Criteria |
| :--- | :--- | :--- | :--- |
| **2.1** | **Develop Cypher Traversal** | **Cypher path matching** `(a)<-[:REL*]-(b)`. | The raw Cypher query correctly traces the prerequisite chain and calculates depth. |
| **2.2** | **Implement Roadmap Resolver** | FastAPI/Strawberry resolver for **`knowledgeRoadmap`**. | The query successfully executes the Cypher traversal and maps the result to the `RoadmapNode` GraphQL type. |
| **2.3** | **Implement Context Resolver** | Implement the `interdisciplinaryContext` resolver. | The API can serve complex queries showing figures active at a specific time. |
