"""
Format F: Python+Markdown Pseudo-Code

Author: andreas@siglochconsulting

Python-like pseudo-code with Markdown structure for maximum readability.
Combines Python operators with Markdown sections.
Target: 28-45 tokens/node (vs Format E: 26-43).
"""

from typing import Dict
from collections import defaultdict
from .base_serializer import BaseSerializer


class FormatFSerializer(BaseSerializer):
    """
    Format F: Python+Markdown Pseudo-Code

    Structure:
    # === Graph Name ===

    ## Nodes

    ### Systems (SYS)
    SystemName = "SY:SystemName.001"  # Description

    ### Functions (FUNC)
    FunctionName = "FN:FunctionName.001"  # Description

    ## Relationships

    ### Flow (flow)
    SourceName >> TargetName: "Flow description"

    ### Satisfy (satisfy)
    FunctionName -> RequirementName

    ### Allocate (allocate)
    ModuleName << [Function1, Function2]

    Operators:
    - >> : flow, compose
    - -> : satisfy
    - ~> : verify
    - << : allocate
    - <-> : relation
    """

    def serialize(self, graph: Dict) -> str:
        """
        Serialize graph to Format F (Python+Markdown pseudo-code).

        Args:
            graph: Graph dictionary with semantic_id added

        Returns:
            Python+Markdown pseudo-code string
        """
        # Ensure semantic IDs are generated
        if not graph['nodes'] or 'semantic_id' not in graph['nodes'][0]:
            graph = self.generate_semantic_ids(graph)

        lines = []

        # Header with graph name
        graph_name = graph.get('name', 'Systems Engineering Graph')
        lines.append(f"# === {graph_name} ===")
        lines.append("")

        # Nodes section
        lines.append("## Nodes")
        lines.append("")

        # Group nodes by type
        nodes_by_type = defaultdict(list)
        for node in graph['nodes']:
            nodes_by_type[node['type']].append(node)

        # Type headers with full names
        type_headers = {
            'SYS': 'Systems (SYS)',
            'UC': 'Use Cases (UC)',
            'ACTOR': 'Actors (ACTOR)',
            'FCHAIN': 'Function Chains (FCHAIN)',
            'FUNC': 'Functions (FUNC)',
            'REQ': 'Requirements (REQ)',
            'TEST': 'Tests (TEST)',
            'MOD': 'Modules (MOD)',
            'SCHEMA': 'Schemas (SCHEMA)'
        }

        # Node type order (ontology hierarchy)
        type_order = ['SYS', 'UC', 'ACTOR', 'FCHAIN', 'FUNC', 'REQ', 'TEST', 'MOD', 'SCHEMA']

        # Serialize nodes grouped by type
        for node_type in type_order:
            if node_type in nodes_by_type:
                lines.append(f"### {type_headers[node_type]}")

                for node in sorted(nodes_by_type[node_type], key=lambda n: n['Name']):
                    type_code = self.type_codes[node_type]
                    counter = node['semantic_id'].split('.')[-1]
                    desc = node.get('Descr', '')

                    # Truncate long descriptions
                    if len(desc) > 60:
                        desc = desc[:57] + "..."

                    # Node format: Name = "TypeCode:Name.Counter"  # Description
                    lines.append(f"{node['Name']} = \"{type_code}:{node['Name']}.{counter}\"  # {desc}")

                lines.append("")

        # Relationships section
        lines.append("## Relationships")
        lines.append("")

        # Group relationships by type
        rels_by_type = defaultdict(list)
        for rel in graph['relationships']:
            rels_by_type[rel['type']].append(rel)

        # Relationship headers
        rel_headers = {
            'compose': 'Composition (compose)',
            'flow': 'Flow (flow)',
            'satisfy': 'Satisfy (satisfy)',
            'verify': 'Verify (verify)',
            'allocate': 'Allocate (allocate)',
            'relation': 'Relation (relation)'
        }

        # Operators for each relationship type
        operators = {
            'compose': '>>',
            'flow': '>>',
            'satisfy': '->',
            'verify': '~>',
            'allocate': '<<',
            'relation': '<->'
        }

        # Process relationships in order
        rel_order = ['compose', 'flow', 'satisfy', 'verify', 'allocate', 'relation']

        for rel_type in rel_order:
            if rel_type not in rels_by_type:
                continue

            lines.append(f"### {rel_headers[rel_type]}")

            # Group allocate relationships by source (module)
            if rel_type == 'allocate':
                allocations = defaultdict(list)
                for rel in rels_by_type[rel_type]:
                    source_node = self._find_node(graph, rel['source'])
                    target_node = self._find_node(graph, rel['target'])
                    if source_node and target_node:
                        allocations[source_node['Name']].append(target_node['Name'])

                # Serialize grouped allocations
                for source_name in sorted(allocations.keys()):
                    targets = sorted(allocations[source_name])
                    op = operators[rel_type]

                    if len(targets) == 1:
                        lines.append(f"{source_name} {op} {targets[0]}")
                    else:
                        target_list = ', '.join(targets)
                        lines.append(f"{source_name} {op} [{target_list}]")

            else:
                # Regular relationships (1:1)
                for rel in rels_by_type[rel_type]:
                    source_node = self._find_node(graph, rel['source'])
                    target_node = self._find_node(graph, rel['target'])

                    if not source_node or not target_node:
                        continue

                    op = operators[rel_type]

                    # Flow relationships include description
                    if rel_type == 'flow':
                        flow_desc = rel.get('FlowDescr', '')
                        if flow_desc:
                            lines.append(f"{source_node['Name']} {op} {target_node['Name']}: \"{flow_desc}\"")
                        else:
                            lines.append(f"{source_node['Name']} {op} {target_node['Name']}")
                    else:
                        lines.append(f"{source_node['Name']} {op} {target_node['Name']}")

            lines.append("")

        return '\n'.join(lines)

    def _find_node(self, graph: Dict, uuid: str) -> Dict:
        """
        Find node by UUID.

        Args:
            graph: Graph dictionary
            uuid: Node UUID

        Returns:
            Node dictionary or None if not found
        """
        for node in graph['nodes']:
            if node['uuid'] == uuid:
                return node
        return None
