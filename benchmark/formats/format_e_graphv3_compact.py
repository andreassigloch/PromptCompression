"""
Format E: GraphV3+ Compact

Author: andreas@siglochconsulting

Ultra-compact markdown format.
Pipe-separated nodes, arrow operators for relationships.
~5-7 tokens/element.
"""

from typing import Dict
from collections import defaultdict
from .base_serializer import BaseSerializer


class FormatESerializer(BaseSerializer):
    """
    Format E: GraphV3+ Compact format (Simplified).

    Structure:
    ## Nodes
    SY:System.001|UC:UseCase.001|AC:Actor.001
    FN:Func.001|FN:Func.002
    RQ:Req.001|TS:Test.001|MD:Module.001

    ## Edges
    AC:Actor.001 -fl-> FN:Func.001 (data flow)
    FN:Func.001 -fl-> FN:Func.002 (processed data)
    FN:Func.001 -sf-> RQ:Req.001
    RQ:Req.001 -vf-> TS:Test.001
    MD:Module.001 -al-> [FN:Func.001, FN:Func.002]

    Edge operators:
    - -fl-> : flow
    - -sf-> : satisfy
    - -vf-> : verify
    - -al-> : allocate
    - -cp-> : compose
    - -rl-> : relation
    """

    def serialize(self, graph: Dict) -> str:
        """
        Serialize graph to Format E.

        Args:
            graph: Graph dictionary with semantic_id added

        Returns:
            Compact markdown string
        """
        # Ensure semantic IDs are generated
        if 'semantic_id' not in graph['nodes'][0]:
            graph = self.generate_semantic_ids(graph)

        lines = []

        # Group nodes by type
        nodes_by_type = defaultdict(list)
        for node in graph['nodes']:
            nodes_by_type[node['type']].append(node)

        # Nodes section - pipe-separated by type
        lines.append("## Nodes")

        # Order by ontology order
        type_order = ['SYS', 'UC', 'ACTOR', 'FCHAIN', 'FUNC', 'REQ', 'TEST', 'MOD', 'SCHEMA']

        for node_type in type_order:
            if node_type in nodes_by_type:
                type_code = self.type_codes[node_type]
                node_ids = [f"{type_code}:{node['Name']}.{node['semantic_id'].split('.')[-1]}"
                           for node in nodes_by_type[node_type]]
                lines.append('|'.join(node_ids))

        lines.append("")

        # Edges section - unified format for all relationship types
        lines.append("## Edges")

        # Map relationship types to arrow operators (ASCII for compatibility)
        arrow_ops = {
            'flow': '-fl->',
            'satisfy': '-sf->',
            'verify': '-vf->',
            'allocate': '-al->',
            'compose': '-cp->',
            'relation': '-rl->'
        }

        # Group relationships that need aggregation (1:n patterns)
        grouped_rels = defaultdict(lambda: defaultdict(list))
        simple_rels = []

        for rel in graph['relationships']:
            rel_type = rel['type']
            # Compose and allocate often have 1:n patterns - group them
            if rel_type in ['compose', 'allocate']:
                grouped_rels[rel_type][rel['source']].append(rel['target'])
            else:
                simple_rels.append(rel)

        # Process simple (1:1) relationships
        for rel in simple_rels:
            source_node = self._find_node(graph, rel['source'])
            target_node = self._find_node(graph, rel['target'])
            if not source_node or not target_node:
                continue

            source_code = self.type_codes[source_node['type']]
            target_code = self.type_codes[target_node['type']]
            source_counter = source_node['semantic_id'].split('.')[-1]
            target_counter = target_node['semantic_id'].split('.')[-1]

            arrow = arrow_ops.get(rel['type'], '--rl→')
            edge_str = f"{source_code}:{source_node['Name']}.{source_counter} {arrow} {target_code}:{target_node['Name']}.{target_counter}"

            # Add flow description if present
            if rel['type'] == 'flow':
                flow_desc = rel.get('FlowDescr', '')
                if flow_desc:
                    edge_str += f" ({flow_desc})"

            lines.append(edge_str)

        # Process grouped relationships (compose, allocate)
        for rel_type, source_to_targets in grouped_rels.items():
            arrow = arrow_ops[rel_type]

            for source_uuid, target_uuids in source_to_targets.items():
                source_node = self._find_node(graph, source_uuid)
                if not source_node:
                    continue

                source_code = self.type_codes[source_node['type']]
                source_counter = source_node['semantic_id'].split('.')[-1]

                # Build target list
                target_strs = []
                max_display = 5 if rel_type == 'compose' else len(target_uuids)

                for target_uuid in target_uuids[:max_display]:
                    target_node = self._find_node(graph, target_uuid)
                    if target_node:
                        target_code = self.type_codes[target_node['type']]
                        target_counter = target_node['semantic_id'].split('.')[-1]
                        target_strs.append(f"{target_code}:{target_node['Name']}.{target_counter}")

                # Add ellipsis for truncated compose relationships
                if rel_type == 'compose' and len(target_uuids) > max_display:
                    target_strs.append(f"...+{len(target_uuids) - max_display}")

                # Format as single or array
                if len(target_strs) > 1:
                    target_str = f"[{', '.join(target_strs)}]"
                elif target_strs:
                    target_str = target_strs[0]
                else:
                    continue

                lines.append(f"{source_code}:{source_node['Name']}.{source_counter} {arrow} {target_str}")

        return '\n'.join(lines)

    def _find_node(self, graph: Dict, uuid: str) -> Dict:
        """Find node by UUID."""
        for node in graph['nodes']:
            if node['uuid'] == uuid:
                return node
        return {}
