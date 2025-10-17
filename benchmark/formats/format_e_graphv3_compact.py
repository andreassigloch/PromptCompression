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
    Format E: GraphV3+ Compact format.

    Structure:
    ## Nodes
    SY:System.001|UC:UseCase.001|AC:Actor.001
    FN:Func.001|FN:Func.002
    RQ:Req.001|TS:Test.001|MD:Module.001

    ## Flows
    AC:Actor.001 → FN:Func.001 → FN:Func.002 → AC:Actor.001

    ## Links
    FN:Func.001 --sf→ RQ:Req.001
    RQ:Req.001 --vf→ TS:Test.001
    MD:Module.001 --al→ [FN:Func.001, FN:Func.002]

    Arrow operators:
    - → : flow
    - --sf→ : satisfy
    - --vf→ : verify
    - --al→ : allocate
    - --cp→ : compose
    - --rl→ : relation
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

        # Group relationships by type
        rels_by_type = defaultdict(list)
        for rel in graph['relationships']:
            rels_by_type[rel['type']].append(rel)

        # Flow relationships
        if 'flow' in rels_by_type:
            lines.append("## Flows")
            for rel in rels_by_type['flow']:
                source_node = self._find_node(graph, rel['source'])
                target_node = self._find_node(graph, rel['target'])
                source_code = self.type_codes[source_node['type']]
                target_code = self.type_codes[target_node['type']]
                source_counter = source_node['semantic_id'].split('.')[-1]
                target_counter = target_node['semantic_id'].split('.')[-1]

                flow_desc = rel.get('FlowDescr', '')
                if flow_desc:
                    lines.append(f"{source_code}:{source_node['Name']}.{source_counter} → {target_code}:{target_node['Name']}.{target_counter} ({flow_desc})")
                else:
                    lines.append(f"{source_code}:{source_node['Name']}.{source_counter} → {target_code}:{target_node['Name']}.{target_counter}")
            lines.append("")

        # Non-flow relationships
        lines.append("## Links")

        # Satisfy
        if 'satisfy' in rels_by_type:
            for rel in rels_by_type['satisfy']:
                source_node = self._find_node(graph, rel['source'])
                target_node = self._find_node(graph, rel['target'])
                source_code = self.type_codes[source_node['type']]
                target_code = self.type_codes[target_node['type']]
                source_counter = source_node['semantic_id'].split('.')[-1]
                target_counter = target_node['semantic_id'].split('.')[-1]
                lines.append(f"{source_code}:{source_node['Name']}.{source_counter} --sf→ {target_code}:{target_node['Name']}.{target_counter}")

        # Verify
        if 'verify' in rels_by_type:
            for rel in rels_by_type['verify']:
                source_node = self._find_node(graph, rel['source'])
                target_node = self._find_node(graph, rel['target'])
                source_code = self.type_codes[source_node['type']]
                target_code = self.type_codes[target_node['type']]
                source_counter = source_node['semantic_id'].split('.')[-1]
                target_counter = target_node['semantic_id'].split('.')[-1]
                lines.append(f"{source_code}:{source_node['Name']}.{source_counter} --vf→ {target_code}:{target_node['Name']}.{target_counter}")

        # Allocate (group by source for 1:n relationships)
        if 'allocate' in rels_by_type:
            allocations = defaultdict(list)
            for rel in rels_by_type['allocate']:
                allocations[rel['source']].append(rel['target'])

            for source_uuid, target_uuids in allocations.items():
                source_node = self._find_node(graph, source_uuid)
                source_code = self.type_codes[source_node['type']]
                source_counter = source_node['semantic_id'].split('.')[-1]

                target_strs = []
                for target_uuid in target_uuids:
                    target_node = self._find_node(graph, target_uuid)
                    target_code = self.type_codes[target_node['type']]
                    target_counter = target_node['semantic_id'].split('.')[-1]
                    target_strs.append(f"{target_code}:{target_node['Name']}.{target_counter}")

                if len(target_strs) > 1:
                    lines.append(f"{source_code}:{source_node['Name']}.{source_counter} --al→ [{', '.join(target_strs)}]")
                else:
                    lines.append(f"{source_code}:{source_node['Name']}.{source_counter} --al→ {target_strs[0]}")

        # Compose (group by source)
        if 'compose' in rels_by_type:
            compositions = defaultdict(list)
            for rel in rels_by_type['compose']:
                compositions[rel['source']].append(rel['target'])

            for source_uuid, target_uuids in compositions.items():
                source_node = self._find_node(graph, source_uuid)
                if not source_node:
                    continue
                source_code = self.type_codes[source_node['type']]
                source_counter = source_node['semantic_id'].split('.')[-1]

                target_strs = []
                for target_uuid in target_uuids[:5]:  # Limit display to first 5
                    target_node = self._find_node(graph, target_uuid)
                    if target_node:
                        target_code = self.type_codes[target_node['type']]
                        target_counter = target_node['semantic_id'].split('.')[-1]
                        target_strs.append(f"{target_code}:{target_node['Name']}.{target_counter}")

                if len(target_uuids) > 5:
                    target_strs.append(f"...+{len(target_uuids) - 5}")

                if len(target_strs) > 1:
                    lines.append(f"{source_code}:{source_node['Name']}.{source_counter} --cp→ [{', '.join(target_strs)}]")
                elif target_strs:
                    lines.append(f"{source_code}:{source_node['Name']}.{source_counter} --cp→ {target_strs[0]}")

        # Relation
        if 'relation' in rels_by_type:
            for rel in rels_by_type['relation']:
                source_node = self._find_node(graph, rel['source'])
                target_node = self._find_node(graph, rel['target'])
                source_code = self.type_codes[source_node['type']]
                target_code = self.type_codes[target_node['type']]
                source_counter = source_node['semantic_id'].split('.')[-1]
                target_counter = target_node['semantic_id'].split('.')[-1]
                lines.append(f"{source_code}:{source_node['Name']}.{source_counter} --rl→ {target_code}:{target_node['Name']}.{target_counter}")

        return '\n'.join(lines)

    def _find_node(self, graph: Dict, uuid: str) -> Dict:
        """Find node by UUID."""
        for node in graph['nodes']:
            if node['uuid'] == uuid:
                return node
        return {}
