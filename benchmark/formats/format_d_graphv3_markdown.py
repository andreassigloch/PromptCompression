"""
Format D: GraphV3+ Markdown (Full Ontology)

Author: andreas@siglochconsulting

ClaudeGraph v3 syntax extended for full systems engineering ontology.
Grouped by node type with inline relationships.
~8-10 tokens/element.
"""

from typing import Dict, List
from collections import defaultdict
from .base_serializer import BaseSerializer


class FormatDSerializer(BaseSerializer):
    """
    Format D: GraphV3+ Markdown format.

    Structure:
    # System: SystemName

    ## Use Cases
    UC:CaseName -> FC:ChainName

    ## Actors
    AC:ActorName

    ## Function Chains
    FC:ChainName -> FN:Func1 -> FN:Func2

    ## Functions
    FN:FuncName - Description (SemanticID)

    ## Requirements
    RQ:ReqName - Description (SemanticID)

    ## Tests
    TS:TestName - Description (SemanticID)

    ## Modules
    MD:ModName -> FN:Func1, FN:Func2

    ## Schemas
    SC:SchemaName{field:type, field2:type}

    ## Relationships
    # Flow
    AC:Actor -> FN:Func1(SC:Data) -> FN:Func2 -> AC:Actor

    # Satisfy
    FN:Func -> RQ:Req

    # Verify
    RQ:Req -> TS:Test
    """

    def serialize(self, graph: Dict) -> str:
        """
        Serialize graph to Format D.

        Args:
            graph: Graph dictionary with semantic_id added

        Returns:
            Markdown string
        """
        # Ensure semantic IDs are generated
        if 'semantic_id' not in graph['nodes'][0]:
            graph = self.generate_semantic_ids(graph)

        lines = []

        # Group nodes by type
        nodes_by_type = defaultdict(list)
        for node in graph['nodes']:
            nodes_by_type[node['type']].append(node)

        # System header
        sys_nodes = nodes_by_type.get('SYS', [])
        if sys_nodes:
            lines.append(f"# System: {sys_nodes[0]['Name']}\n")

        # Use Cases
        if 'UC' in nodes_by_type:
            lines.append("## Use Cases")
            for node in nodes_by_type['UC']:
                type_code = self.type_codes[node['type']]
                lines.append(f"{type_code}:{node['Name']} - {node['Descr']}")
            lines.append("")

        # Actors
        if 'ACTOR' in nodes_by_type:
            lines.append("## Actors")
            for node in nodes_by_type['ACTOR']:
                type_code = self.type_codes[node['type']]
                lines.append(f"{type_code}:{node['Name']} - {node['Descr']}")
            lines.append("")

        # Function Chains
        if 'FCHAIN' in nodes_by_type:
            lines.append("## Function Chains")
            for node in nodes_by_type['FCHAIN']:
                type_code = self.type_codes[node['type']]
                lines.append(f"{type_code}:{node['Name']} - {node['Descr']}")
            lines.append("")

        # Functions
        if 'FUNC' in nodes_by_type:
            lines.append("## Functions")
            for node in nodes_by_type['FUNC']:
                type_code = self.type_codes[node['type']]
                lines.append(f"{type_code}:{node['Name']} - {node['Descr']} ({node['semantic_id']})")
            lines.append("")

        # Requirements
        if 'REQ' in nodes_by_type:
            lines.append("## Requirements")
            for node in nodes_by_type['REQ']:
                type_code = self.type_codes[node['type']]
                lines.append(f"{type_code}:{node['Name']} - {node['Descr']} ({node['semantic_id']})")
            lines.append("")

        # Tests
        if 'TEST' in nodes_by_type:
            lines.append("## Tests")
            for node in nodes_by_type['TEST']:
                type_code = self.type_codes[node['type']]
                lines.append(f"{type_code}:{node['Name']} - {node['Descr']} ({node['semantic_id']})")
            lines.append("")

        # Modules
        if 'MOD' in nodes_by_type:
            lines.append("## Modules")
            for node in nodes_by_type['MOD']:
                type_code = self.type_codes[node['type']]
                lines.append(f"{type_code}:{node['Name']} - {node['Descr']} ({node['semantic_id']})")
            lines.append("")

        # Schemas
        if 'SCHEMA' in nodes_by_type:
            lines.append("## Schemas")
            for node in nodes_by_type['SCHEMA']:
                type_code = self.type_codes[node['type']]
                struct = node.get('Struct', '')
                # Convert pipe-separated to comma-separated
                struct_formatted = struct.replace('|', ', ')
                lines.append(f"{type_code}:{node['Name']} {{{struct_formatted}}}")
            lines.append("")

        # Relationships section
        lines.append("## Relationships\n")

        # Group relationships by type
        rels_by_type = defaultdict(list)
        for rel in graph['relationships']:
            rels_by_type[rel['type']].append(rel)

        # Satisfy relationships
        if 'satisfy' in rels_by_type:
            lines.append("### Satisfy")
            for rel in rels_by_type['satisfy']:
                source_node = self._find_node(graph, rel['source'])
                target_node = self._find_node(graph, rel['target'])
                source_code = self.type_codes[source_node['type']]
                target_code = self.type_codes[target_node['type']]
                lines.append(f"{source_code}:{source_node['Name']} → {target_code}:{target_node['Name']}")
            lines.append("")

        # Verify relationships
        if 'verify' in rels_by_type:
            lines.append("### Verify")
            for rel in rels_by_type['verify']:
                source_node = self._find_node(graph, rel['source'])
                target_node = self._find_node(graph, rel['target'])
                source_code = self.type_codes[source_node['type']]
                target_code = self.type_codes[target_node['type']]
                lines.append(f"{source_code}:{source_node['Name']} → {target_code}:{target_node['Name']}")
            lines.append("")

        # Allocate relationships
        if 'allocate' in rels_by_type:
            lines.append("### Allocate")
            for rel in rels_by_type['allocate']:
                source_node = self._find_node(graph, rel['source'])
                target_node = self._find_node(graph, rel['target'])
                source_code = self.type_codes[source_node['type']]
                target_code = self.type_codes[target_node['type']]
                lines.append(f"{source_code}:{source_node['Name']} → {target_code}:{target_node['Name']}")
            lines.append("")

        # Flow relationships (show as chains)
        if 'flow' in rels_by_type:
            lines.append("### Flow Chains")
            flow_chains = self._construct_flow_chains(graph, rels_by_type['flow'])
            for chain in flow_chains:
                lines.append(chain)
            lines.append("")

        return '\n'.join(lines)

    def _find_node(self, graph: Dict, uuid: str) -> Dict:
        """Find node by UUID."""
        for node in graph['nodes']:
            if node['uuid'] == uuid:
                return node
        return {}

    def _construct_flow_chains(self, graph: Dict, flow_rels: List) -> List[str]:
        """Construct readable flow chains from flow relationships."""
        chains = []
        for rel in flow_rels:
            source_node = self._find_node(graph, rel['source'])
            target_node = self._find_node(graph, rel['target'])
            source_code = self.type_codes[source_node['type']]
            target_code = self.type_codes[target_node['type']]
            flow_desc = rel.get('FlowDescr', '')

            if flow_desc:
                chains.append(f"{source_code}:{source_node['Name']} → {target_code}:{target_node['Name']} ({flow_desc})")
            else:
                chains.append(f"{source_code}:{source_node['Name']} → {target_code}:{target_node['Name']}")

        return chains
