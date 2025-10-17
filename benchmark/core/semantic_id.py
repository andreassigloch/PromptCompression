"""
Semantic ID Generator

Author: andreas@siglochconsulting

Generates semantic IDs in format: {Name}.{TypeCode}.{Counter}
Examples: ParseInput.FN.001, AuthModule.MD.002
"""

import re
from typing import Dict, Tuple
from collections import defaultdict


class SemanticIDGenerator:
    """
    Generates semantic IDs for graph nodes with collision-free counters.

    Format: {Name}.{TypeCode}.{Counter}
    - Name: PascalCase, max 25 chars
    - TypeCode: 2-character code from ontology schema
    - Counter: 3-digit zero-padded number ensuring uniqueness
    """

    def __init__(self, type_codes: Dict[str, str]):
        """
        Initialize generator with type codes from ontology schema.

        Args:
            type_codes: Mapping of full type names to 2-char codes
                       e.g., {"FUNC": "FN", "MOD": "MD"}
        """
        self.type_codes = type_codes
        self.counters: Dict[Tuple[str, str], int] = defaultdict(int)
        self.id_to_uuid: Dict[str, str] = {}
        self.uuid_to_id: Dict[str, str] = {}

    def sanitize_name(self, name: str) -> str:
        """
        Sanitize name to PascalCase, max 25 chars.

        Args:
            name: Original name

        Returns:
            Sanitized name in PascalCase
        """
        # Remove special characters, keep alphanumeric
        clean = re.sub(r'[^a-zA-Z0-9]', '', name)

        # Ensure starts with uppercase
        if clean and not clean[0].isupper():
            clean = clean[0].upper() + clean[1:]

        # Truncate to 25 chars
        return clean[:25]

    def generate(self, name: str, node_type: str, uuid: str) -> str:
        """
        Generate semantic ID for a node.

        Args:
            name: Node name (will be sanitized)
            node_type: Full type name (e.g., "FUNC", "MOD")
            uuid: Node's UUID for bidirectional mapping

        Returns:
            Semantic ID string

        Raises:
            ValueError: If type code not found in schema
        """
        if node_type not in self.type_codes:
            raise ValueError(f"Unknown node type: {node_type}")

        sanitized_name = self.sanitize_name(name)
        type_code = self.type_codes[node_type]

        # Increment counter for this (name, type) pair
        key = (sanitized_name, type_code)
        self.counters[key] += 1
        counter = self.counters[key]

        # Format: Name.TC.NNN
        semantic_id = f"{sanitized_name}.{type_code}.{counter:03d}"

        # Store bidirectional mapping
        self.id_to_uuid[semantic_id] = uuid
        self.uuid_to_id[uuid] = semantic_id

        return semantic_id

    def get_uuid(self, semantic_id: str) -> str:
        """Get UUID for a semantic ID."""
        return self.id_to_uuid.get(semantic_id, "")

    def get_semantic_id(self, uuid: str) -> str:
        """Get semantic ID for a UUID."""
        return self.uuid_to_id.get(uuid, "")

    def reset(self):
        """Reset all counters and mappings."""
        self.counters.clear()
        self.id_to_uuid.clear()
        self.uuid_to_id.clear()
