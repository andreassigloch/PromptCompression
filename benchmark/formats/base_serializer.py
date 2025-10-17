"""
Base Serializer

Author: andreas@siglochconsulting

Base class for all format serializers.
"""

from abc import ABC, abstractmethod
from typing import Dict, List
import sys
import os

# Add parent directory to path to import core modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.semantic_id import SemanticIDGenerator


class BaseSerializer(ABC):
    """
    Abstract base class for graph serializers.

    All format serializers must implement serialize() method.
    """

    def __init__(self, ontology_schema: Dict):
        """
        Initialize serializer with ontology schema.

        Args:
            ontology_schema: Loaded ontology schema dictionary
        """
        self.schema = ontology_schema
        self.type_codes = self._extract_type_codes()
        self.rel_codes = self._extract_relationship_codes()
        self.id_generator = SemanticIDGenerator(self.type_codes)

    def _extract_type_codes(self) -> Dict[str, str]:
        """
        Extract type codes from ontology schema.

        Returns:
            Dictionary mapping full type names to 2-char codes
        """
        codes = {}
        for type_name, type_def in self.schema['schema']['nodes'].items():
            codes[type_name] = type_def['code']
        return codes

    def _extract_relationship_codes(self) -> Dict[str, str]:
        """
        Extract relationship codes from ontology schema.

        Returns:
            Dictionary mapping full relationship names to 2-char codes
        """
        codes = {}
        for rel_name, rel_def in self.schema['schema']['relationships'].items():
            codes[rel_name] = rel_def['code']
        return codes

    def generate_semantic_ids(self, graph: Dict) -> Dict:
        """
        Add semantic IDs to graph nodes.

        Args:
            graph: Graph dictionary with nodes and relationships

        Returns:
            Graph dictionary with semantic_id added to each node
        """
        for node in graph['nodes']:
            semantic_id = self.id_generator.generate(
                node['Name'],
                node['type'],
                node['uuid']
            )
            node['semantic_id'] = semantic_id

        return graph

    @abstractmethod
    def serialize(self, graph: Dict) -> str:
        """
        Serialize graph to specific format.

        Args:
            graph: Graph dictionary

        Returns:
            Serialized graph as string
        """
        pass

    def get_nesting_relationships(self) -> List[str]:
        """
        Get list of relationship types that are nesting.

        Returns:
            List of relationship type names
        """
        nesting = []
        for rel_name, rel_def in self.schema['schema']['relationships'].items():
            if rel_def.get('isNesting', False):
                nesting.append(rel_name)
        return nesting

    def is_nesting_relationship(self, rel_type: str) -> bool:
        """
        Check if relationship type is nesting.

        Args:
            rel_type: Relationship type name

        Returns:
            True if nesting, False otherwise
        """
        rel_def = self.schema['schema']['relationships'].get(rel_type, {})
        return rel_def.get('isNesting', False)
