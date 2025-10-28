#!/usr/bin/env python3
"""
Main Benchmark Script

Author: andreas@siglochconsulting

Runs complete benchmark suite:
1. Uses pre-generated graphs (G0: 14 nodes for local models, G1: 50 nodes, G3: 200 nodes)
2. Serializes graphs in active formats (A, D, E, F - B and C removed)
3. Collects token metrics
4. Generates comparison report

Note: G2 (100 nodes) removed from test cycle to streamline testing.
Format F is Python+Markdown pseudo-code for improved readability.
"""

import json
import sys
from pathlib import Path

# Add benchmark module to path
sys.path.insert(0, str(Path(__file__).parent))

from benchmark.formats.format_a_flat_json import FormatASerializer
from benchmark.formats.format_d_graphv3_markdown import FormatDSerializer
from benchmark.formats.format_e_graphv3_compact import FormatESerializer
from benchmark.formats.format_f_pseudo_python import FormatFSerializer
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

    # Load pre-generated test graphs (G0, G1, G3 - G2 removed)
    test_graph_ids = ["G0", "G1", "G3"]

    graphs = {}
    print("Loading test graphs...")
    for graph_id in test_graph_ids:
        graph_path = f"benchmark/results/graphs/{graph_id}.json"
        print(f"  {graph_id}: Loading from {graph_path}")
        with open(graph_path, 'r') as f:
            graph = json.load(f)

        graphs[graph_id] = graph
        actual_size = len(graph["nodes"])
        actual_edges = len(graph["relationships"])
        print(f"    ✓ Loaded {actual_size} nodes, {actual_edges} relationships")

    print()

    # Initialize format serializers (B and C removed from test suite)
    print("Initializing format serializers...")
    serializers = {
        "A": FormatASerializer(schema),
        "D": FormatDSerializer(schema),
        "E": FormatESerializer(schema),
        "F": FormatFSerializer(schema)
    }
    print(f"  ✓ Loaded {len(serializers)} format serializers (A, D, E, F)")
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

    print()

    # Display summary
    print("=" * 70)
    print("Benchmark Complete")
    print("=" * 70)
    print()
    print(runner.generate_summary_report())


if __name__ == "__main__":
    main()
