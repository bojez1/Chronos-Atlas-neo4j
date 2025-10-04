# 2\. 🌊 DATA FLOW AND SCALING: ETL & Operational Stability

## 2.1 The Two-Phase Data Flow Cycle

### **Phase A: The Offline ETL Pipeline**

| Stage | Action | Tool / Logic | Notes |
| :--- | :--- | :--- | :--- |
| **1. Extraction** | Fetching raw data from Wikidata. | Python (`SPARQLWrapper`) | Queries are targeted for the "Big Bang" load. |
| **2. Transformation** | Cleaning and structuring the raw data. | Python ETL Logic | Converts Wikidata properties into our defined Node labels and Relationship types. |
| **3. Loading** | Inserting transformed data into Neo4j. | **Cypher `MERGE`** | Data is loaded idempotently. `MERGE` finds an existing node/relationship or creates it if it doesn't exist, preventing duplicates. |

### **Phase B: The Online API Serving Pipeline**

This is handled by FastAPI and the Neo4j driver, which manages an efficient connection pool to the database.

## 2.2 Database Scaling (Neo4j)

| Strategy | Implementation | Benefit |
| :--- | :--- | :--- |
| **Indexing** | Implement property indexes defined in the architecture. | Speeds up entry-point lookups for graph traversals (e.g., finding the starting concept). |
| **Caching (L1)** | **Redis Caching** for query results. | Provides sub-millisecond retrieval for frequently requested roadmaps, reducing database load. |
| **Clustering** | (Future Scaling) Deploy a **Neo4j Causal Cluster**. | Distributes read queries across multiple follower instances, dramatically increasing read throughput for the API. |

## 2.3 Query Performance Target

* **Uncached:** Under **200 milliseconds** (Neo4j is optimized for this).
* **Cached:** Under **50 milliseconds**.
