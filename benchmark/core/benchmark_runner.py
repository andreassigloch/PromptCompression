"""
Benchmark Runner

Author: andreas@siglochconsulting

Runs benchmarks across all format variants and collects metrics.
"""

import json
import time
from typing import Dict, List
from pathlib import Path
import sys
import os

# Add parent directories to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.token_counter import TokenCounter


class BenchmarkRunner:
    """
    Executes benchmark tests across format variants.

    Collects metrics:
    - Input tokens (serialized graph size)
    - Tokens per node
    - Serialization time
    - Format-specific statistics
    """

    def __init__(self, config_path: str = "benchmark/config.json"):
        """
        Initialize benchmark runner.

        Args:
            config_path: Path to configuration file
        """
        with open(config_path, 'r') as f:
            self.config = json.load(f)

        self.token_counter = TokenCounter()
        self.results = []

    def run_benchmark(self, graph: Dict, format_serializer, format_name: str, graph_name: str) -> Dict:
        """
        Run benchmark for a single format variant.

        Args:
            graph: Graph dictionary
            format_serializer: Serializer instance
            format_name: Format identifier (A, B, C, D, E)
            graph_name: Graph identifier (G1, G2, G3)

        Returns:
            Metrics dictionary
        """
        # Generate semantic IDs
        graph_with_ids = format_serializer.generate_semantic_ids(graph)

        # Serialize
        start_time = time.time()
        serialized = format_serializer.serialize(graph_with_ids)
        serialization_time = time.time() - start_time

        # Count tokens
        token_count = self.token_counter.count(serialized)
        tokens_per_node = self.token_counter.count_per_node(serialized, len(graph['nodes']))

        # Collect metrics
        metrics = {
            "format": format_name,
            "graph": graph_name,
            "node_count": len(graph['nodes']),
            "edge_count": len(graph['relationships']),
            "total_tokens": token_count,
            "tokens_per_node": round(tokens_per_node, 2),
            "serialization_time_ms": round(serialization_time * 1000, 2),
            "serialized_size_bytes": len(serialized.encode('utf-8')),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }

        # Calculate nesting percentage
        nesting_count = sum(1 for rel in graph['relationships']
                          if format_serializer.is_nesting_relationship(rel['type']))
        nesting_percent = round((nesting_count / len(graph['relationships'])) * 100, 1) if graph['relationships'] else 0
        metrics["nesting_percent"] = nesting_percent

        self.results.append(metrics)
        return metrics

    def save_serialized_output(self, serialized: str, format_name: str, graph_name: str, output_dir: str = "benchmark/results/serialized"):
        """
        Save serialized graph to file.

        Args:
            serialized: Serialized graph string
            format_name: Format identifier
            graph_name: Graph identifier
            output_dir: Output directory path
        """
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        output_path = Path(output_dir) / f"format_{format_name}_{graph_name}.txt"

        with open(output_path, 'w') as f:
            f.write(serialized)

    def save_metrics(self, output_path: str = "benchmark/results/metrics/benchmark_results.json"):
        """
        Save collected metrics to JSON file.

        Args:
            output_path: Path to output JSON file
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)

    def generate_summary_report(self) -> str:
        """
        Generate human-readable summary report.

        Returns:
            Markdown-formatted summary string
        """
        if not self.results:
            return "No benchmark results available."

        lines = ["# Benchmark Results Summary\n"]

        # Group by graph
        from collections import defaultdict
        by_graph = defaultdict(list)
        for result in self.results:
            by_graph[result['graph']].append(result)

        for graph_name, graph_results in sorted(by_graph.items()):
            lines.append(f"## {graph_name}")
            lines.append(f"Nodes: {graph_results[0]['node_count']}, Edges: {graph_results[0]['edge_count']}\n")

            lines.append("| Format | Total Tokens | Tokens/Node | Nesting % | Time (ms) |")
            lines.append("|--------|-------------|-------------|-----------|-----------|")

            for result in sorted(graph_results, key=lambda x: x['format']):
                lines.append(f"| {result['format']} | {result['total_tokens']} | {result['tokens_per_node']} | {result['nesting_percent']}% | {result['serialization_time_ms']} |")

            lines.append("")

        # Overall rankings
        lines.append("## Token Efficiency Rankings\n")
        sorted_results = sorted(self.results, key=lambda x: x['tokens_per_node'])

        lines.append("| Rank | Format | Graph | Tokens/Node | Total Tokens |")
        lines.append("|------|--------|-------|-------------|--------------|")

        for i, result in enumerate(sorted_results[:10], 1):
            lines.append(f"| {i} | {result['format']} | {result['graph']} | {result['tokens_per_node']} | {result['total_tokens']} |")

        return '\n'.join(lines)

    def save_summary_report(self, output_path: str = "benchmark/results/reports/serialization_benchmark.md"):
        """
        Save summary report to markdown file with versioning.

        Args:
            output_path: Path to output markdown file
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        # Add counter if file exists
        base_path = Path(output_path)
        if base_path.exists():
            counter = 1
            while True:
                stem = base_path.stem
                new_path = base_path.parent / f"{stem}_{counter:03d}{base_path.suffix}"
                if not new_path.exists():
                    output_path = str(new_path)
                    break
                counter += 1

        summary = self.generate_summary_report()
        with open(output_path, 'w') as f:
            f.write(summary)

        print(f"  Note: Serialization benchmark results saved to {output_path}")
