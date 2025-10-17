#!/usr/bin/env python3
"""
Main Benchmark Script

Author: andreas@siglochconsulting

Runs complete benchmark suite:
1. Extends base graph to target sizes (G1: 50, G2: 100, G3: 150+ nodes)
2. Serializes graphs in all formats (A-E)
3. Collects token metrics
4. Generates comparison report
"""

import json
import sys
from pathlib import Path

# Add benchmark module to path
sys.path.insert(0, str(Path(__file__).parent))

from benchmark.generators.graph_extender import GraphExtender
from benchmark.formats.format_a_flat_json import FormatASerializer
from benchmark.formats.format_b_minimal_json import FormatBSerializer
from benchmark.formats.format_c_hybrid_json import FormatCSerializer
from benchmark.formats.format_d_graphv3_markdown import FormatDSerializer
from benchmark.formats.format_e_graphv3_compact import FormatESerializer
from benchmark.core.benchmark_runner import BenchmarkRunner


def load_ontology_schema(schema_path: str = "ontology_schema.json") -> dict:
    """Load ontology schema."""
    with open(schema_path, 'r') as f:
        return json.load(f)


def main():
    """Run complete benchmark suite."""
    print("=" * 70)
    print("Graph Serialization Benchmark")
    print("Evaluating LLM Token Efficiency")
    print("=" * 70)
    print()

    # Load ontology schema
    print("Loading ontology schema...")
    schema = load_ontology_schema()
    print(f"  ✓ Loaded schema version {schema['version']}")
    print()

    # Initialize graph extender
    print("Initializing graph extender...")
    extender = GraphExtender(schema)
    print("  ✓ Graph extender ready")
    print()

    # Load base graph
    base_graph_path = "UrbanMobilityVehicle-2.json"
    print(f"Loading base graph: {base_graph_path}")
    base_graph = extender.load_graph(base_graph_path)
    base_node_count = len(base_graph['nodes'])
    print(f"  ✓ Loaded {base_node_count} nodes, {len(base_graph['relationships'])} relationships")
    print()

    # Generate test graphs
    test_graphs = {
        "G1": {"size": 50, "nesting_percent": 20},
        "G2": {"size": 100, "nesting_percent": 40},
        "G3": {"size": 200, "nesting_percent": 60}
    }

    graphs = {}
    print("Generating test graphs...")
    for graph_id, config in test_graphs.items():
        target_size = config["size"]
        nesting_pct = config["nesting_percent"]

        if base_node_count >= target_size:
            # Use subset of base graph
            print(f"  {graph_id}: Using first {target_size} nodes from base graph")
            graph = {
                "nodes": base_graph["nodes"][:target_size],
                "relationships": [
                    r for r in base_graph["relationships"]
                    if r["source"] in [n["uuid"] for n in base_graph["nodes"][:target_size]]
                    and r["target"] in [n["uuid"] for n in base_graph["nodes"][:target_size]]
                ],
                "systemUuid": base_graph["systemUuid"]
            }
        else:
            # Extend base graph
            print(f"  {graph_id}: Extending to {target_size} nodes (target nesting: {nesting_pct}%)")
            graph = extender.extend_to_target(
                json.loads(json.dumps(base_graph)),  # Deep copy
                target_size,
                nesting_pct
            )

        graphs[graph_id] = graph
        actual_size = len(graph["nodes"])
        actual_edges = len(graph["relationships"])
        print(f"    ✓ Generated {actual_size} nodes, {actual_edges} relationships")

        # Save generated graph
        output_dir = Path("benchmark/results/graphs")
        output_dir.mkdir(parents=True, exist_ok=True)
        extender.save_graph(graph, str(output_dir / f"{graph_id}.json"))

    print()

    # Initialize format serializers
    print("Initializing format serializers...")
    serializers = {
        "A": FormatASerializer(schema),
        "B": FormatBSerializer(schema),
        "C": FormatCSerializer(schema),
        "D": FormatDSerializer(schema),
        "E": FormatESerializer(schema)
    }
    print(f"  ✓ Loaded {len(serializers)} format serializers")
    print()

    # Initialize benchmark runner
    print("Initializing benchmark runner...")
    runner = BenchmarkRunner()
    print("  ✓ Benchmark runner ready")
    print()

    # Run benchmarks
    print("=" * 70)
    print("Running Benchmarks")
    print("=" * 70)
    print()

    total_tests = len(graphs) * len(serializers)
    current_test = 0

    for graph_id, graph in graphs.items():
        print(f"Graph: {graph_id} ({len(graph['nodes'])} nodes)")
        print("-" * 70)

        for format_name, serializer in serializers.items():
            current_test += 1
            progress = f"[{current_test}/{total_tests}]"

            print(f"  {progress} Format {format_name}...", end=" ", flush=True)

            # Run benchmark
            metrics = runner.run_benchmark(graph, serializer, format_name, graph_id)

            # Save serialized output
            serialized = serializer.serialize(serializer.generate_semantic_ids(graph))
            runner.save_serialized_output(serialized, format_name, graph_id)

            print(f"✓ {metrics['total_tokens']} tokens ({metrics['tokens_per_node']} per node)")

        print()

    # Save results
    print("=" * 70)
    print("Saving Results")
    print("=" * 70)
    print()

    print("Saving metrics...")
    runner.save_metrics()
    print("  ✓ Saved to benchmark/results/metrics/benchmark_results.json")

    print("Generating summary report...")
    runner.save_summary_report()
    print("  ✓ Saved to benchmark/results/reports/summary.md")

    print()

    # Display summary
    print("=" * 70)
    print("Benchmark Complete")
    print("=" * 70)
    print()
    print(runner.generate_summary_report())


if __name__ == "__main__":
    main()
