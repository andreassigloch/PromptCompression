"""
Format B: Minimal JSON + 2-char codes

Author: andreas@siglochconsulting

Abbreviated keys, 2-char type codes.
Eliminates redundant properties.
All nodes, then all edges.
"""

import json
from typing import Dict
from .base_serializer import BaseSerializer


class FormatBSerializer(BaseSerializer):
    """
    Format B: Minimal JSON with abbreviated keys.

    Structure:
    {
      "n": [
        {"i": "ParseInput.FN.001", "d": "Parses user input"},
        ...
      ],
      "e": [
        ["ParseInput.FN.001", "ValidateData.FN.002", "fl", "parsed data"],
        ...
      ]
    }

    Key abbreviations:
    - n: nodes
    - i: id
    - d: descr (description)
    - s: struct (for SCHEMA nodes)
    - e: edges
    """

    def serialize(self, graph: Dict) -> str:
        """
        Serialize graph to Format B.

        Args:
            graph: Graph dictionary with semantic_id added

        Returns:
            JSON string (compact, no indentation)
        """
        # Ensure semantic IDs are generated
        if 'semantic_id' not in graph['nodes'][0]:
            graph = self.generate_semantic_ids(graph)

        output = {
            "n": [],
            "e": []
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

            output['n'].append(node_data)

        # Serialize edges
        for rel in graph['relationships']:
            source_id = self.id_generator.get_semantic_id(rel['source'])
            target_id = self.id_generator.get_semantic_id(rel['target'])
            rel_code = self.rel_codes[rel['type']]

            edge = [source_id, target_id, rel_code]

            # Add flow properties if present
            if rel['type'] == 'flow':
                flow_desc = rel.get('FlowDescr', '')
                if flow_desc:
                    edge.append(flow_desc)

            output['e'].append(edge)

        # Compact JSON (no spaces, no indentation)
        return json.dumps(output, separators=(',', ':'))
