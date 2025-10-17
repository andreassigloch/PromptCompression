"""
Format A: Flat JSON (Baseline)

Author: andreas@siglochconsulting

Full properties with 2-char type codes.
All nodes listed, then all edges.
No optimization - baseline for comparison.
"""

import json
from typing import Dict
from .base_serializer import BaseSerializer


class FormatASerializer(BaseSerializer):
    """
    Format A: Flat JSON with full properties.

    Structure:
    {
      "nodes": [
        {"id": "ParseInput.FN.001", "Name": "ParseInput", "Descr": "...", "Type": "FUNC"},
        ...
      ],
      "edges": [
        ["ParseInput.FN.001", "ValidateData.FN.002", "fl", "parsed data"],
        ...
      ]
    }
    """

    def serialize(self, graph: Dict) -> str:
        """
        Serialize graph to Format A.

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
            "edges": []
        }

        # Serialize nodes with full properties
        for node in graph['nodes']:
            node_data = {
                "id": node['semantic_id'],
                "Name": node['Name'],
                "Descr": node['Descr'],
                "Type": node['type']
            }

            # Add SCHEMA-specific Struct field if present
            if node['type'] == 'SCHEMA' and 'Struct' in node:
                node_data['Struct'] = node['Struct']

            output['nodes'].append(node_data)

        # Serialize edges
        for rel in graph['relationships']:
            source_id = self.id_generator.get_semantic_id(rel['source'])
            target_id = self.id_generator.get_semantic_id(rel['target'])
            rel_code = self.rel_codes[rel['type']]

            edge = [source_id, target_id, rel_code]

            # Add flow properties if present
            if rel['type'] == 'flow':
                edge.append(rel.get('FlowDescr', ''))
                if 'FlowDef' in rel:
                    edge.append(rel['FlowDef'])

            output['edges'].append(edge)

        return json.dumps(output, indent=2)
