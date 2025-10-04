"""
Data loading module for Chronos Atlas.

Handles the Extract, Transform, and Load (ETL) process:
1. Extracts data from the Wikidata SPARQL endpoint for Agents, Works, and Concepts.
2. Transforms the raw results into a graph structure compliant with the project's schema.
3. Loads the data into Neo4j using idempotent Cypher queries.
"""
import logging
import textwrap
import time
from SPARQLWrapper import SPARQLWrapper, JSON

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- SPARQL QUERIES ---

# Fetches influential figures (Agents) born after 1500, their core details, and influence relationships.
SPARQL_AGENTS_QUERY = textwrap.dedent("""
    SELECT ?agent ?agentLabel ?birthDate ?deathDate
    WHERE {{
        ?agent wdt:P31 wd:Q5; # Instance of human
               wdt:P569 ?birthDate.
        FILTER(YEAR(?birthDate) > 1500).
        
        SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
    }}
    LIMIT {limit} OFFSET {offset}
""")

# Fetches notable works, their publication dates, and their foundational works.
SPARQL_WORKS_QUERY = textwrap.dedent("""
    SELECT ?work ?workLabel ?publicationDate
    WHERE {{
        ?work wdt:P31/wdt:P279* wd:Q47461344; # Instance of/subclass of "work"
              wdt:P577 ?publicationDate. # Publication date
              
        SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
    }}
    LIMIT {limit} OFFSET {offset}
""")

# Fetches concepts, their definitions, and prerequisite relationships.
SPARQL_CONCEPTS_QUERY = textwrap.dedent("""
    SELECT ?concept ?conceptLabel ?conceptDefinition
    WHERE {{
        ?concept wdt:P31/wdt:P279* wd:Q82544. # Instance of/subclass of "academic discipline" or a similar broad concept
        
        OPTIONAL {{ ?concept schema:description ?conceptDefinition. FILTER(LANG(?conceptDefinition) = "en"). }}
        
        SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
    }}
    LIMIT {limit} OFFSET {offset}
""")


def _fetch_data_from_wikidata(sparql_endpoint, query_template, limit, batch_size, user_agent):
    """Fetches data in batches from a SPARQL endpoint."""
    offset = 0
    while offset < limit:
        batch_limit = min(batch_size, limit - offset)
        query = query_template.format(limit=batch_limit, offset=offset)
        
        sparql = SPARQLWrapper(sparql_endpoint)
        sparql.setQuery(query)
        sparql.setTimeout(60)
        sparql.setReturnFormat(JSON)
        sparql.addCustomHttpHeader("User-Agent", user_agent)
        
        logger.info(f"Fetching batch: offset={offset}, limit={batch_limit}")
        try:
            results = sparql.query().convert()
            bindings = results.get("results", {}).get("bindings", [])
            if not bindings:
                logger.info("No more results from Wikidata.")
                break
            yield bindings
            offset += batch_limit
            time.sleep(1)  # Be polite to the API
        except Exception as e:
            logger.error(f"Failed to fetch SPARQL data: {e}")
            break

def _clean_uri(uri: str) -> str:
    """Extracts the ID (e.g., Q1234) from a full Wikidata URI."""
    return uri.split('/')[-1] if uri else None

def _standardize_date(date_str: str) -> str:
    """Ensures date is in YYYY-MM-DD format."""
    if not date_str:
        return None
    return date_str.split('T')[0]

def _transform_to_graph(bindings, entity_type):
    """Transforms SPARQL results into nodes and relationships."""
    nodes = {}
    relationships = []

    for item in bindings:
        if entity_type == "Agent":
            agent_id = _clean_uri(item.get("agent", {}).get("value"))
            if not agent_id: continue
            
            nodes[agent_id] = {
                "id": agent_id,
                "name": item.get("agentLabel", {}).get("value", agent_id),
                "birthDate": _standardize_date(item.get("birthDate", {}).get("value")),
                "deathDate": _standardize_date(item.get("deathDate", {}).get("value")),
                "discipline": item.get("disciplineLabel", {}).get("value"),
                "label": "Agent"
            }
            
            influenced_id = _clean_uri(item.get("influenced", {}).get("value"))
            if influenced_id:
                relationships.append({"source": agent_id, "target": influenced_id, "type": "INFLUENCED"})

        elif entity_type == "Work":
            work_id = _clean_uri(item.get("work", {}).get("value"))
            if not work_id: continue

            nodes[work_id] = {
                "id": work_id,
                "title": item.get("workLabel", {}).get("value", work_id),
                "publicationDate": _standardize_date(item.get("publicationDate", {}).get("value")),
                "label": "Work"
            }
            
            author_id = _clean_uri(item.get("author", {}).get("value"))
            if author_id:
                relationships.append({"source": author_id, "target": work_id, "type": "AUTHORED"})

            built_on_id = _clean_uri(item.get("builtOn", {}).get("value"))
            if built_on_id:
                relationships.append({"source": work_id, "target": built_on_id, "type": "BUILT_ON"})

        elif entity_type == "Concept":
            concept_id = _clean_uri(item.get("concept", {}).get("value"))
            if not concept_id: continue

            nodes[concept_id] = {
                "id": concept_id,
                "name": item.get("conceptLabel", {}).get("value", concept_id),
                "definition": item.get("conceptDefinition", {}).get("value"),
                "field": item.get("fieldLabel", {}).get("value"),
                "label": "Concept"
            }
            
            prereq_id = _clean_uri(item.get("prereq", {}).get("value"))
            if prereq_id:
                relationships.append({"source": prereq_id, "target": concept_id, "type": "PREREQUISITE_FOR"})

    return list(nodes.values()), relationships


def _load_data_to_neo4j(driver, database, nodes, relationships):
    """Loads a batch of nodes and relationships into Neo4j using idempotent queries."""
    if not nodes and not relationships:
        logger.info("Nothing to load.")
        return

    # Idempotent query to merge nodes
    cypher_merge_nodes = textwrap.dedent("""
        UNWIND $nodes AS node_data
        MERGE (n {id: node_data.id})
        SET n += apoc.map.clean(node_data, ["id", "label"], []), n[node_data.label] = true
    """)
    
    # Idempotent query to merge relationships
    cypher_merge_rels = textwrap.dedent("""
        UNWIND $relationships AS rel_data
        MATCH (source {id: rel_data.source})
        MATCH (target {id: rel_data.target})
        CALL apoc.create.relationship(source, rel_data.type, {}, target) YIELD rel
        RETURN count(rel) AS created_rels
    """)

    with driver.session(database=database) as session:
        try:
            summary = session.write_transaction(
                lambda tx: tx.run(cypher_merge_nodes, nodes=nodes).consume()
            )
            logger.info(f"Merged {summary.counters.nodes_created} nodes, set {summary.counters.properties_set} properties.")

            if relationships:
                summary = session.write_transaction(
                    lambda tx: tx.run(cypher_merge_rels, relationships=relationships).consume()
                )
                logger.info(f"Merged {summary.counters.relationships_created} relationships.")
        except Exception as e:
            logger.error(f"Failed to write to Neo4j: {e}")


def load_wikidata_to_neo4j(driver, settings, limit: int):
    """
    Main entry point for the ETL process. Orchestrates data fetching, transformation, and loading.
    
    Args:
        driver: The initialized neo4j.GraphDatabase.driver instance.
        settings: The configuration object (from config.py).
        limit: The maximum number of items to fetch for each entity type.
    """
    etl_tasks = {
        "Agent": SPARQL_AGENTS_QUERY,
        "Work": SPARQL_WORKS_QUERY,
        "Concept": SPARQL_CONCEPTS_QUERY,
    }

    for entity_type, query_template in etl_tasks.items():
        logger.info(f"--- Starting ETL for {entity_type} ---")
        
        data_generator = _fetch_data_from_wikidata(
            sparql_endpoint=settings.WIKIDATA_SPARQL_ENDPOINT,
            query_template=query_template,
            limit=limit,
            batch_size=settings.WIKIDATA_BATCH_SIZE,
            user_agent=settings.WIKIDATA_USER_AGENT
        )
        
        for batch_bindings in data_generator:
            nodes, relationships = _transform_to_graph(batch_bindings, entity_type)
            _load_data_to_neo4j(driver, settings.NEO4J_DATABASE, nodes, relationships)
            
    logger.info("--- ETL Process Complete ---")