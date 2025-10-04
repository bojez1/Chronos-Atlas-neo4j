# 5\. 🗃️ WIKIDATA ETL SPEC: Data Sourcing & Quality

This blueprint documents the rules for the ETL process, ensuring the "Big Bang" data load is consistent.

## 5.1 ETL Processing Rules

### A. Idempotency

The ETL process **must** be idempotent. When loading data into Neo4j, it must use **`MERGE`** queries based on the entity's unique `id`. `MERGE` ensures that a node or relationship is created only if it does not already exist, preventing duplicates.

**Example `MERGE` for an Agent:**
`MERGE (a:Agent {id: $agent_id}) ON CREATE SET a.name = $name, a.birthDate = $birth_date`

### B. Date Standardization

All dates from Wikidata must be converted to the standard `YYYY-MM-DD` format. If only a year is provided, it defaults to `YYYY-01-01`.

### C. Relationship Mapping Priority

The raw data is mapped to our four discrete Relationship Types.

| Our `RelationshipType` | Target Wikidata Properties (P-numbers) | Notes on Transformation |
| :--- | :--- | :--- |
| **`:INFLUENCED`** | `P737` (influenced by), `P800` (notable work) | `MERGE (a1:Agent {id: ...}) MERGE (a2:Agent {id: ...}) MERGE (a1)-[:INFLUENCED]->(a2)` |
| **`:PREREQUISITE_FOR`** | `P279` (subclass of), `P155` (follows) | **CRITICAL.** Maps Concept prerequisites. |
| **`:BUILT_ON`** | `P361` (part of), `P144` (based on) | Used for `:Work` to `:Work` relationships. |
| **`:ASSOCIATED_WITH`** | `P1889` (different from), `P31` (instance of) | General association between an `:Agent` and a `:Concept`. |

## 5.2 Initial "Big Bang" SPARQL Scope

Target figures with high-profile awards, from core disciplines, and born after 1500 AD. The SPARQL query must extract the prerequisite chain for foundational concepts to ensure the `:PREREQUISITE_FOR` relationships are fully populated.
