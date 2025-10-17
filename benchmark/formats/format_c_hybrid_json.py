"""
Format C: Hybrid JSON (Nesting optimized)

Author: andreas@siglochconsulting

Separate nesting section for isNesting relationships.
Flat edges for non-nesting relationships.
2-char codes, minimal properties.
"""

import json
from typing import Dict
from collections import defaultdict
from .base_serializer import BaseSerializer


class FormatCSerializer(BaseSerializer):
    """
    Format C: Hybrid JSON with nesting optimization.

    Structure:
    {
      "nodes": [
        {"i": "AuthModule.MD.001", "d": "Authentication module"},
        {"i": "ParseInput.FN.001", "d": "Parses credentials"}
      ],
      "nesting": {
        "AuthModule.MD.001": {
          "al": ["ParseInput.FN.001", "ValidateToken.FN.002"]
        }
      },
      "edges": [
        ["User.AC.001", "ParseInput.FN.001", "fl", "credentials"]
      ]
    }

    Nesting relationships (isNesting: true):
    - compose (cp)
    - satisfy (sf)
    - allocate (al)

    Non-nesting relationships (isNesting: false):
    - flow (fl)
    - verify (vf)
    - relation (rl)
    """

    def serialize(self, graph: Dict) -> str:
        """
        Serialize graph to Format C.

        Args:
            graph: Graph dictionary with semantic_id added

        Returns:
            JSON string
        """
        # Ensure semantic IDs are generated
        if 'semantic_id' not in graph['nodes'][0]:
            graph = self.generate_semantic_ids(graph)

        output = {
            "nodes": [],
            "nesting": defaultdict(lambda: defaultdict(list)),
            "edges": []
        }

        # Serialize nodes with minimal properties
        for node in graph['nodes']:
            node_data = {
                "i": node['semantic_id'],
                "d": node['Descr']
            }

            # Add SCHEMA-specific Struct field if present
            if node['type'] == 'SCHEMA' and 'Struct' in node:
                node_data['s'] = node['Struct']

            output['nodes'].append(node_data)

        # Separate nesting and non-nesting relationships
        for rel in graph['relationships']:
            source_id = self.id_generator.get_semantic_id(rel['source'])
            target_id = self.id_generator.get_semantic_id(rel['target'])
            rel_code = self.rel_codes[rel['type']]

            if self.is_nesting_relationship(rel['type']):
                # Group by parent (source) and relationship type
                output['nesting'][source_id][rel_code].append(target_id)
            else:
                # Non-nesting: use flat edge list
                edge = [source_id, target_id, rel_code]

                # Add flow properties if present
                if rel['type'] == 'flow':
                    flow_desc = rel.get('FlowDescr', '')
                    if flow_desc:
                        edge.append(flow_desc)

                output['edges'].append(edge)

        # Convert nesting defaultdict to regular dict
        output['nesting'] = {
            parent: dict(rels)
            for parent, rels in output['nesting'].items()
        }

        return json.dumps(output, indent=2)
