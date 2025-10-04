"""
Command-Line Interface (CLI) for Chronos Atlas.

This script manages database setup and ETL processes (data loading) by fetching 
data from Wikidata and ingesting it into Neo4j using optimized Cypher.
"""
import click
import logging
from neo4j import GraphDatabase
# textwrap and SPARQLWrapper are no longer needed here
# from SPARQLWrapper import SPARQLWrapper, JSON
# import textwrap 

import sys
import os
# Add the project root to the path to import config
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Import settings and the new ETL loading function
from config import settings
from etl.wikidata_loader import load_wikidata_to_neo4j

# Set up logging for CLI output
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s %(levelname)s %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# --- 1. Database Utilities ---

def get_neo4j_driver():
    """Initializes and returns a synchronous Neo4j driver based on settings."""
    logger.info(f"Attempting to connect to Neo4j at: {settings.NEO4J_URI}...")
    try:
        logger.debug(f"Creating Neo4j driver with auth user: {settings.NEO4J_USER}")
        driver = GraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
        )
        logger.debug("Driver created, verifying connectivity")
        driver.verify_connectivity() 
        logger.info("Neo4j driver initialized successfully.")
        return driver
    except Exception as e:
        logger.error(f"FATAL: Could not connect to Neo4j. Error: {e}")
        logger.error("Please ensure your Neo4j container is running.")
        sys.exit(1)


# --- 2. CLI Commands (Click) ---

@click.group()
def cli():
    """Command Line Interface for Chronos Atlas project management."""
    pass

@cli.command("setup_database")
def setup_database():
    """Initializes the Neo4j database: applies constraints and indexes."""
    driver = get_neo4j_driver()
    logger.info("Running database setup commands...")

    # Define Cypher commands for constraints and indexes
    constraints = [
        "CREATE CONSTRAINT IF NOT EXISTS FOR (c:Concept) REQUIRE c.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (a:Agent) REQUIRE a.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (w:Work) REQUIRE w.id IS UNIQUE",
    ]

    try:
        with driver.session(database=settings.NEO4J_DATABASE) as session:
            for command in constraints:
                session.run(command)
                logger.info(f"Executed: {command.split('(')[0]}...")
        logger.info("Database setup complete. Constraints and indexes are ready.")
    except Exception as e:
        logger.error(f"Error during database setup: {e}")
    finally:
        driver.close()


@cli.command("load_data")
@click.option('--limit', default=500, type=int, help='Max number of items to fetch from Wikidata.')
def load_data(limit):
    """
    Runs the ETL process: Fetches data from Wikidata and loads it into Neo4j.
    """
    logger.info(f"Starting ETL process. Fetching up to {limit} items from Wikidata...")
    
    driver = get_neo4j_driver()
    
    try:
        # Delegation of the core ETL process to the imported function
        logger.debug(f"Calling load_wikidata_to_neo4j with limit={limit}")
        load_wikidata_to_neo4j(driver, settings, limit)
        logger.info("ETL process completed successfully")
    except Exception as e:
        logger.error(f"Error during ETL process: {e}")
        raise
    finally:
        logger.debug("Closing Neo4j driver")
        driver.close()

if __name__ == '__main__':
    cli()
