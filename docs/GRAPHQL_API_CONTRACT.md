# 4\. 🤝 GRAPHQL API CONTRACT: Frontend Specification

This document defines the strict contract between the **FastAPI/Strawberry backend** and the **Nextra frontend**.

**Note:** While the API contract is stable, the underlying implementation of the resolvers has been completely rewritten to use the **Neo4j Python Driver** and execute **Cypher queries** instead of SQL. The frontend remains unaffected by this backend technology switch.

## 4.1 Core Types

| GraphQL Type | Description | Key Fields & Types |
| :--- | :--- | :--- |
| **`Agent`** | A historical figure or entity. | `id: ID!`, `name: String!`, `birthDate: Date`, etc. |
| **`Work`** | A published output. | `id: ID!`, `title: String!`, `publicationDate: Date`, etc. |
| **`Concept`** | An abstract idea or academic concept. | `id: ID!`, `name: String!`, `definition: String`, etc. |
| **`RoadmapNode`** | Composite type for recursive output. | `concept: Concept!`, **`depth: Int!`** |

## 4.3 Root Queries (Frontend Endpoints)

| Query Name | Arguments | Returns | Purpose |
| :--- | :--- | :--- | :--- |
| `timelineFigures` | `discipline: [String]`, `yearRange: [Int]` | `[Agent!]` | Populates the main timeline view. |
| `figureDetail` | `id: ID!` | `Agent` | Fetches a single figure and their direct connections. |
| **`knowledgeRoadmap`** | `conceptId: ID!` | **`[RoadmapNode!]`** | **Core Feature.** Traces prerequisite lineage using a **Cypher graph traversal**. |
| `interdisciplinaryContext` | `year: Int!`, `fields: [String]` | `[Agent!]` | Finds contemporaries across different fields. |
