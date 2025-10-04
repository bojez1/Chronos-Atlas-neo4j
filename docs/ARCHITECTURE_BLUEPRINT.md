# 1\. 🏗️ ARCHITECTURE BLUEPRINT: Knowledge Graph Model & Stack

The Chronos Atlas is built upon a fully decoupled, asynchronous architecture optimized for high-performance graph traversal.

## 1.1 Stack Justification

| Component | Technology | Rationale |
| :--- | :--- | :--- |
| **API Framework** | **FastAPI (Python)** | **Asynchronous Performance.** Provides high throughput for concurrent frontend requests and handles concurrent database I/O efficiently. |
| **GraphQL Layer** | **Strawberry** | **Pythonic & Async-Native.** Integrates seamlessly with FastAPI's asynchronous nature. |
| **Database** | **Neo4j** | **Native Graph Power.** The ideal choice for this project. It stores data as a graph, making relationship-based queries (like tracing prerequisites) incredibly fast and intuitive using its native query language, **Cypher**. |
| **DB Driver** | **Neo4j Python Driver** | The official, high-performance driver for connecting Python applications to Neo4j, with full support for asynchronous operations. |

## 1.2 Knowledge Graph Schema (Neo4j Model)

The data is structured around three primary Node labels and four explicit Relationship types.

### **Node Labels**

| Label | Description | Key Properties |
| :--- | :--- | :--- |
| **`:Agent`** | A historical figure, group, or institution. | `id` (Unique), `name`, `birthDate`, `deathDate`, `discipline` |
| **`:Work`** | A published output (book, theory, discovery). | `id` (Unique), `title`, `publicationDate`, `type` |
| **`:Concept`** | An abstract idea or academic concept. | `id` (Unique), `name`, `definition`, `field` |

### **Relationship Types**

| Type | Structure | Description |
| :--- | :--- | :--- |
| **`:INFLUENCED`** | `(:Agent)-[:INFLUENCED]->(:Agent)` | Represents general intellectual debt. |
| **`:PREREQUISITE_FOR`** | `(:Concept)-[:PREREQUISITE_FOR]->(:Concept)` | **CRITICAL.** The core relationship for the Roadmap feature. |
| **`:BUILT_ON`** | `(:Work)-[:BUILT_ON]->(:Work)` | Shows explicit dependency or derivation. |
| **`:ASSOCIATED_WITH`** | `(:Agent)-[:ASSOCIATED_WITH]->(:Concept)` | General association. |

## 1.3 Key Querying Strategy

The `knowledgeRoadmap` GraphQL resolver will execute a single, elegant Cypher query.

**Example Cypher Query for the Roadmap:**
This query finds a starting concept (e.g., 'Relativity') and follows the `:PREREQUISITE_FOR` relationships backward, returning each prerequisite concept and its distance (depth) from the start.

```cypher
MATCH path = (start_concept:Concept {id: $conceptId})<-[:PREREQUISITE_FOR*1..]-(prereq:Concept)
RETURN prereq AS concept, length(path) AS depth
ORDER BY depth
```

## 1.4 Indexing Strategy

To ensure fast lookups, indexes will be created on the unique `id` property for each node label.

* `CREATE INDEX ON :Agent(id)`
* `CREATE INDEX ON :Work(id)`
* `CREATE INDEX ON :Concept(id)`
