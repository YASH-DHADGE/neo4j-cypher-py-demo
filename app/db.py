"""Shared connection to Neo4j. Settings come from the .env file."""
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j.exceptions import AuthError, ServiceUnavailable, SessionExpired

ROOT = Path(__file__).resolve().parent.parent


def connect(wait_seconds=120):
    """Return a driver, waiting while Neo4j is still starting."""
    load_dotenv(ROOT / ".env")
    password = os.getenv("NEO4J_PASSWORD")
    if not password:
        sys.exit("No password found. Copy .env.example to .env first.")
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    driver = GraphDatabase.driver(uri, auth=("neo4j", password))

    deadline = time.time() + wait_seconds
    while True:
        try:
            driver.verify_connectivity()
            return driver
        except AuthError:
            sys.exit("Wrong password: .env does not match the one Neo4j was first started with.")
        except (ServiceUnavailable, SessionExpired):
            if time.time() > deadline:
                sys.exit(f"Cannot reach Neo4j at {uri}. Check: docker compose logs neo4j")
            time.sleep(3)
