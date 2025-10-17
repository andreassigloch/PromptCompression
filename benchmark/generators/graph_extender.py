"""
Graph Extender

Author: andreas@siglochconsulting

Extends existing graphs to target sizes while maintaining ontology compliance.
Generates additional nodes (MOD, REQ, TEST, SCHEMA) to reach target node counts.
"""

import json
import uuid
from typing import Dict, List, Tuple
from collections import defaultdict


class GraphExtender:
    """
    Extends graphs by adding compliant nodes and relationships.

    Strategy:
    1. Add MOD nodes (modules) for system organization
    2. Add REQ nodes to satisfy functions (ontology rule: FUNC must have ≥1 REQ)
    3. Add TEST nodes to verify requirements (ontology rule: REQ must have ≥1 TEST)
    4. Add SCHEMA nodes for data structures used in flows
    5. Add allocate relationships (MOD→FUNC, ontology rule: FUNC needs exactly 1 MOD)
    """

    def __init__(self, ontology_schema: Dict):
        """
        Initialize extender with ontology schema.

        Args:
            ontology_schema: Loaded ontology schema dictionary
        """
        self.schema = ontology_schema
        self.node_counts = defaultdict(int)

    def load_graph(self, graph_path: str) -> Dict:
        """
        Load graph from JSON file.

        Args:
            graph_path: Path to graph JSON file

        Returns:
            Loaded graph dictionary
        """
        with open(graph_path, 'r') as f:
            return json.load(f)

    def save_graph(self, graph: Dict, output_path: str):
        """
        Save graph to JSON file.

        Args:
            graph: Graph dictionary
            output_path: Path to output JSON file
        """
        with open(output_path, 'w') as f:
            json.dump(graph, f, indent=2)

    def count_nodes_by_type(self, graph: Dict) -> Dict[str, int]:
        """
        Count existing nodes by type.

        Args:
            graph: Graph dictionary

        Returns:
            Dictionary mapping type to count
        """
        counts = defaultdict(int)
        for node in graph['nodes']:
            counts[node['type']] += 1
        return dict(counts)

    def get_functions_without_modules(self, graph: Dict) -> List[str]:
        """
        Find FUNC nodes not allocated to any MOD.

        Args:
            graph: Graph dictionary

        Returns:
            List of FUNC UUIDs without allocation
        """
        func_uuids = {n['uuid'] for n in graph['nodes'] if n['type'] == 'FUNC'}
        allocated_funcs = {r['target'] for r in graph['relationships'] if r['type'] == 'allocate'}
        return list(func_uuids - allocated_funcs)

    def get_functions_without_requirements(self, graph: Dict) -> List[str]:
        """
        Find FUNC nodes without REQ relationships.

        Args:
            graph: Graph dictionary

        Returns:
            List of FUNC UUIDs without requirements
        """
        func_uuids = {n['uuid'] for n in graph['nodes'] if n['type'] == 'FUNC'}
        funcs_with_reqs = {r['source'] for r in graph['relationships'] if r['type'] == 'satisfy' and r['source'] in func_uuids}
        return list(func_uuids - funcs_with_reqs)

    def get_requirements_without_tests(self, graph: Dict) -> List[str]:
        """
        Find REQ nodes without TEST verification.

        Args:
            graph: Graph dictionary

        Returns:
            List of REQ UUIDs without tests
        """
        req_uuids = {n['uuid'] for n in graph['nodes'] if n['type'] == 'REQ'}
        reqs_with_tests = {r['source'] for r in graph['relationships'] if r['type'] == 'verify'}
        return list(req_uuids - reqs_with_tests)

    def extend_to_target(self, graph: Dict, target_size: int, nesting_percent: int = 40) -> Dict:
        """
        Extend graph to target node count.

        Args:
            graph: Source graph dictionary
            target_size: Target number of nodes
            nesting_percent: Desired percentage of nesting relationships (20-60)

        Returns:
            Extended graph dictionary
        """
        current_size = len(graph['nodes'])
        if current_size >= target_size:
            return graph

        nodes_to_add = target_size - current_size

        # Calculate distribution based on ontology compliance
        # Strategy: Add modules, then REQs, then TESTs, then SCHEMAs

        # Count existing nodes
        type_counts = self.count_nodes_by_type(graph)
        func_count = type_counts.get('FUNC', 0)

        # Estimate needs:
        # - Each FUNC needs 1-3 REQs
        # - Each REQ needs 1-2 TESTs
        # - Need ~10% MODs (modules organize functions)
        # - Need ~5% SCHEMAs (data structures)

        modules_to_add = max(1, nodes_to_add // 10)
        schemas_to_add = max(1, nodes_to_add // 20)
        reqs_to_add = max(func_count - type_counts.get('REQ', 0), nodes_to_add // 3)
        tests_to_add = nodes_to_add - modules_to_add - schemas_to_add - reqs_to_add

        # Add modules
        for i in range(modules_to_add):
            self._add_module(graph, i)

        # Allocate functions to modules
        self._allocate_functions_to_modules(graph)

        # Add requirements to functions
        for i in range(reqs_to_add):
            self._add_requirement(graph, i)

        # Add tests to requirements
        for i in range(tests_to_add):
            self._add_test(graph, i)

        # Add schemas
        for i in range(schemas_to_add):
            self._add_schema(graph, i)

        return graph

    def _add_module(self, graph: Dict, index: int):
        """Add a MOD node to graph."""
        module_names = [
            "NavigationModule", "EnergyModule", "SafetyModule", "ComfortModule",
            "ConnectivityModule", "DiagnosticsModule", "StorageModule", "ClimateModule",
            "PowertrainModule", "SensorModule", "ActuatorModule", "ControlModule"
        ]

        name = module_names[index % len(module_names)]
        if index >= len(module_names):
            name = f"{name}{index // len(module_names)}"

        node = {
            "uuid": str(uuid.uuid4()),
            "type": "MOD",
            "Name": name,
            "Descr": f"Module responsible for {name.replace('Module', '').lower()} functionality"
        }
        graph['nodes'].append(node)

        # Compose from SYS
        sys_uuid = graph['systemUuid']
        graph['relationships'].append({
            "uuid": str(uuid.uuid4()),
            "type": "compose",
            "source": sys_uuid,
            "target": node['uuid']
        })

    def _add_requirement(self, graph: Dict, index: int):
        """Add a REQ node to graph."""
        req_types = [
            "Performance", "Reliability", "Safety", "Efficiency", "Usability",
            "Maintainability", "Scalability", "Security", "Compliance", "Accuracy"
        ]

        type_name = req_types[index % len(req_types)]
        name = f"{type_name}Requirement"
        if index >= len(req_types):
            name = f"{name}{index // len(req_types)}"

        node = {
            "uuid": str(uuid.uuid4()),
            "type": "REQ",
            "Name": name,
            "Descr": f"Requirement specifying {type_name.lower()} constraints"
        }
        graph['nodes'].append(node)

    def _add_test(self, graph: Dict, index: int):
        """Add a TEST node to graph."""
        test_types = [
            "UnitTest", "IntegrationTest", "SystemTest", "PerformanceTest",
            "SafetyTest", "RegressionTest", "AcceptanceTest", "StressTest"
        ]

        type_name = test_types[index % len(test_types)]
        name = f"{type_name}"
        if index >= len(test_types):
            name = f"{name}{index // len(test_types)}"

        node = {
            "uuid": str(uuid.uuid4()),
            "type": "TEST",
            "Name": name,
            "Descr": f"Test validating {type_name.replace('Test', '').lower()} behavior"
        }
        graph['nodes'].append(node)

        # Link to a requirement
        reqs_without_tests = self.get_requirements_without_tests(graph)
        if reqs_without_tests:
            req_uuid = reqs_without_tests[0]
        else:
            # Find any REQ
            req_nodes = [n for n in graph['nodes'] if n['type'] == 'REQ']
            if req_nodes:
                req_uuid = req_nodes[index % len(req_nodes)]['uuid']
            else:
                return  # No requirements to link

        graph['relationships'].append({
            "uuid": str(uuid.uuid4()),
            "type": "verify",
            "source": req_uuid,
            "target": node['uuid']
        })

    def _add_schema(self, graph: Dict, index: int):
        """Add a SCHEMA node to graph."""
        schema_names = [
            "UserCredentials", "SessionData", "VehicleState", "NavigationRoute",
            "EnergyMetrics", "SensorReadings", "ControlCommands", "DiagnosticData"
        ]

        name = schema_names[index % len(schema_names)]
        if index >= len(schema_names):
            name = f"{name}{index // len(schema_names)}"

        structures = {
            "UserCredentials": "username:str|password:str|token:str?",
            "SessionData": "session_id:str|user_id:int|expires:datetime",
            "VehicleState": "speed:float|position:gps|battery_level:float",
            "NavigationRoute": "waypoints:list[gps]|distance:float|duration:int",
            "EnergyMetrics": "consumption:float|efficiency:float|range:float",
            "SensorReadings": "timestamp:datetime|sensor_id:str|value:float",
            "ControlCommands": "command_type:enum|parameters:dict|priority:int",
            "DiagnosticData": "error_code:str|severity:enum|timestamp:datetime"
        }

        node = {
            "uuid": str(uuid.uuid4()),
            "type": "SCHEMA",
            "Name": name,
            "Descr": f"Data structure definition for {name}",
            "Struct": structures.get(name, "field1:str|field2:int|field3:bool")
        }
        graph['nodes'].append(node)

    def _allocate_functions_to_modules(self, graph: Dict):
        """Allocate unallocated functions to modules."""
        funcs_without_mods = self.get_functions_without_modules(graph)
        mod_nodes = [n for n in graph['nodes'] if n['type'] == 'MOD']

        if not mod_nodes:
            return

        for func_uuid in funcs_without_mods:
            mod_uuid = mod_nodes[len(funcs_without_mods) % len(mod_nodes)]['uuid']
            graph['relationships'].append({
                "uuid": str(uuid.uuid4()),
                "type": "allocate",
                "source": mod_uuid,
                "target": func_uuid
            })

        # Add satisfy relationships for functions without requirements
        funcs_without_reqs = self.get_functions_without_requirements(graph)
        req_nodes = [n for n in graph['nodes'] if n['type'] == 'REQ']

        if not req_nodes:
            return

        for func_uuid in funcs_without_reqs:
            req_uuid = req_nodes[len(funcs_without_reqs) % len(req_nodes)]['uuid']
            graph['relationships'].append({
                "uuid": str(uuid.uuid4()),
                "type": "satisfy",
                "source": func_uuid,
                "target": req_uuid
            })
