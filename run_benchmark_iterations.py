#!/usr/bin/env python3
"""
Benchmark Iterations Runner

Author: andreas@siglochconsulting

Runs multiple iterations of query tests to get statistically significant results
and flatten out network/traffic variability.

Usage:
    python3 run_benchmark_iterations.py --iterations 5 --query Q1_dependency --format E
    python3 run_benchmark_iterations.py --iterations 5 --all
"""

import argparse
import json
import sys
import time
from pathlib import Path
from statistics import mean, stdev

sys.path.insert(0, str(Path(__file__).parent))

from benchmark.queries.query_runner import QueryRunner


def run_iterations(iterations: int, query_id: str = None, format_name: str = None, all_tests: bool = False):
    """Run multiple iterations and aggregate results."""

    print("=" * 70)
    print(f"Running {iterations} iterations for statistical significance")
    print("=" * 70)
    print()

    all_results = []

    for iteration in range(1, iterations + 1):
        print(f"\n{'=' * 70}")
        print(f"Iteration {iteration}/{iterations}")
        print('=' * 70)

        runner = QueryRunner()

        if all_tests:
            results = runner.run_all_queries()
        elif query_id and format_name:
            results = [runner.run_query(query_id, format_name)]
        elif query_id:
            results = [runner.run_query(query_id, fmt) for fmt in ['A', 'B', 'C', 'D', 'E']]
        elif format_name:
            results = [runner.run_query(qid, format_name) for qid in runner.queries.keys()]
        else:
            print("Error: Must specify --query, --format, or --all")
            sys.exit(1)

        all_results.extend(results)

        # Small delay between iterations to avoid rate limiting
        if iteration < iterations:
            time.sleep(2)

    return all_results


def aggregate_results(all_results):
    """Aggregate results by query_id and format."""
    from collections import defaultdict

    aggregated = defaultdict(lambda: {
        'input_tokens': [],
        'output_tokens': [],
        'total_tokens': [],
        'response_time_sec': [],
        'success_count': 0,
        'total_count': 0
    })

    for result in all_results:
        key = (result['query_id'], result['format'])
        agg = aggregated[key]

        agg['query_id'] = result['query_id']
        agg['query_type'] = result['query_type']
        agg['format'] = result['format']
        agg['graph'] = result['graph']
        agg['query_text'] = result['query_text']

        agg['input_tokens'].append(result['input_tokens'])
        agg['output_tokens'].append(result['output_tokens'])
        agg['total_tokens'].append(result['total_tokens'])
        agg['response_time_sec'].append(result['response_time_sec'])

        if result['success']:
            agg['success_count'] += 1
        agg['total_count'] += 1

    # Calculate statistics
    stats = {}
    for key, agg in aggregated.items():
        stats[key] = {
            'query_id': agg['query_id'],
            'query_type': agg['query_type'],
            'format': agg['format'],
            'graph': agg['graph'],
            'query_text': agg['query_text'],
            'input_tokens': {
                'mean': round(mean(agg['input_tokens']), 1),
                'stdev': round(stdev(agg['input_tokens']), 1) if len(agg['input_tokens']) > 1 else 0,
                'min': min(agg['input_tokens']),
                'max': max(agg['input_tokens'])
            },
            'output_tokens': {
                'mean': round(mean(agg['output_tokens']), 1),
                'stdev': round(stdev(agg['output_tokens']), 1) if len(agg['output_tokens']) > 1 else 0,
                'min': min(agg['output_tokens']),
                'max': max(agg['output_tokens'])
            },
            'total_tokens': {
                'mean': round(mean(agg['total_tokens']), 1),
                'stdev': round(stdev(agg['total_tokens']), 1) if len(agg['total_tokens']) > 1 else 0,
                'min': min(agg['total_tokens']),
                'max': max(agg['total_tokens'])
            },
            'response_time_sec': {
                'mean': round(mean(agg['response_time_sec']), 2),
                'stdev': round(stdev(agg['response_time_sec']), 2) if len(agg['response_time_sec']) > 1 else 0,
                'min': round(min(agg['response_time_sec']), 2),
                'max': round(max(agg['response_time_sec']), 2)
            },
            'success_rate': round(agg['success_count'] / agg['total_count'] * 100, 1),
            'iterations': agg['total_count']
        }

    return stats


def save_aggregated_results(stats, output_path="benchmark/results/metrics/aggregated_results.json"):
    """Save aggregated statistics to JSON."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # Convert tuple keys to strings for JSON
    json_stats = {f"{k[0]}_{k[1]}": v for k, v in stats.items()}

    with open(output_path, 'w') as f:
        json.dump(json_stats, f, indent=2)

    print(f"\n✓ Saved aggregated results to {output_path}")


def generate_summary(stats):
    """Generate summary report."""
    print("\n" + "=" * 70)
    print("AGGREGATED RESULTS SUMMARY")
    print("=" * 70)
    print()

    # Group by query
    from collections import defaultdict
    by_query = defaultdict(list)
    for key, stat in stats.items():
        by_query[stat['query_id']].append(stat)

    for query_id, query_stats in sorted(by_query.items()):
        query_type = query_stats[0]['query_type']
        iterations = query_stats[0]['iterations']

        print(f"Query: {query_id} ({query_type}) - {iterations} iterations per format")
        print("-" * 70)
        print(f"{'Format':<8} {'Tokens (mean±std)':<20} {'Time (mean±std)':<20} {'Success'}")
        print("-" * 70)

        for stat in sorted(query_stats, key=lambda x: x['format']):
            tokens_str = f"{stat['total_tokens']['mean']:.0f}±{stat['total_tokens']['stdev']:.0f}"
            time_str = f"{stat['response_time_sec']['mean']:.2f}±{stat['response_time_sec']['stdev']:.2f}s"
            success_str = f"{stat['success_rate']:.0f}%"

            print(f"{stat['format']:<8} {tokens_str:<20} {time_str:<20} {success_str}")

        print()


def main():
    parser = argparse.ArgumentParser(
        description='Run multiple iterations of query tests for statistical significance',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '--iterations',
        type=int,
        default=5,
        help='Number of iterations to run (default: 5)'
    )

    parser.add_argument(
        '--query',
        type=str,
        help='Query ID to test'
    )

    parser.add_argument(
        '--format',
        type=str,
        choices=['A', 'B', 'C', 'D', 'E'],
        help='Format to test'
    )

    parser.add_argument(
        '--all',
        action='store_true',
        help='Run all queries across all formats'
    )

    args = parser.parse_args()

    if not (args.query or args.format or args.all):
        parser.print_help()
        sys.exit(1)

    # Run iterations
    all_results = run_iterations(
        args.iterations,
        args.query,
        args.format,
        args.all
    )

    # Aggregate results
    print("\n" + "=" * 70)
    print("Aggregating results...")
    print("=" * 70)

    stats = aggregate_results(all_results)

    # Save results
    save_aggregated_results(stats)

    # Generate summary
    generate_summary(stats)

    # Generate visualization
    print("=" * 70)
    print("Generating visualizations...")
    print("=" * 70)
    print("\nRun: python3 visualize_results.py")
    print("     to create charts from aggregated data")


if __name__ == "__main__":
    main()
