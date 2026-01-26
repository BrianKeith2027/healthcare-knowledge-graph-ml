"""
Knowledge Graph Module

Provides Neo4j graph database operations including:
- Schema definitions for healthcare entities
- Cypher query library
- Graph construction and querying utilities

Author: Brian Stratton
"""

from .schema import HealthcareGraphSchema
from .queries import QUERY_REGISTRY, get_query, list_queries

__all__ = [
    "HealthcareGraphSchema",
    "QUERY_REGISTRY",
    "get_query",
    "list_queries",
]
