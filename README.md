# 🧠 Chronos Atlas: The Knowledge Navigator & Curriculum Roadmap (Neo4j Edition)

**A modern, high-performance, data-driven visualization of the lineage of ideas, powered by FastAPI, GraphQL (Strawberry), and Neo4j.**

This project transforms disconnected historical and scientific facts into a visual, relational **Knowledge Graph**. By linking figures, works, and influences across time, Chronos Atlas allows users to map the **lineage of ideas** and build personalized educational roadmaps across disciplines.

## 🚀 Quick Start: Development Environment

All development and administrative tasks are **Docker-first** and executed via `make`.

1. **Start Services:** Build and start the FastAPI (`api`) and Neo4j (`db`) containers.

    ```bash
    make up
    ```

2. **Apply Constraints:** Set up unique constraints in the database to ensure data integrity.

    ```bash
    make neo4j-init
    ```

3. **Load Initial Data:** Execute the "Big Bang" ETL to seed the database with core data.

    ```bash
    make data-load
    ```

4. **Run Tests:** Execute the full test suite against the Neo4j-powered backend.

    ```bash
    make pytest
    ```

The FastAPI application will be accessible at `http://localhost:8000` and the Neo4j Browser at `http://localhost:7474`.

### 🎯 Core Value Proposition: Contextualized Learning at Scale

| Feature | Description |
| :--- | :--- |
| **Knowledge Roadmap Builder** | The core feature. Trace any advanced **Concept** backward to its prerequisite works and foundational concepts, providing a clear, visual curriculum path. |
| **Interdisciplinary Context** | Allows filtering by time, field, and influence to quickly visualize the **simultaneity** of events and contemporaries across different disciplines. |
| **Native Knowledge Graph** | Built on a **Neo4j** foundation with explicit relationship types (`BUILT_ON`, `PREREQUISITE_FOR`, `INFLUENCED`). This enables hyper-fast, deep graph traversals using **Cypher's** variable-length path matching. |
| **Interactive Timeline** | Visually displays the lifespan of **Agents** and the chronological sequencing of their **Works** on a scrollable, zoomable interface. |

-----

## 📚 Project Documentation Hub

| Document | Purpose | Key Content |
| :--- | :--- | :--- |
| **1. `ARCHITECTURE_BLUEPRINT.md`** | **Technical Stack & Schema** | Justifies FastAPI/**Neo4j**, defines the **Node and Relationship Model**, and specifies the **Cypher** query for the Roadmap. |
| **2. `DATA_FLOW_AND_SCALING.md`** | **Operational Logic** | Details the **Asynchronous ETL** pipeline, the **Indexing Strategy**, and the plan for scaling via Redis and a Neo4j Cluster. |
| **3. `EXECUTION_ROADMAP.md`** | **Implementation Plan** | Phase-by-phase plan, prioritizing the core **Roadmap** feature and **Cypher query development**. |
| **4. `GRAPHQL_API_CONTRACT.md`** | **Frontend API Contract** | Defines the strict GraphQL schema. **(This remains unchanged for the frontend)**. |
| **5. `WIKIDATA_ETL_SPEC.md`** | **Data Sourcing & Quality** | Details SPARQL queries and data normalization, with ETL loading logic updated to use Cypher's **`MERGE`** command. |
