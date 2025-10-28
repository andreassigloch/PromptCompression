#!/usr/bin/env python3
"""
Query Testing Script

Author: andreas@siglochconsulting

Runs graph queries using Claude CLI to test LLM comprehension across formats.

Usage:
    # Run single query
    python3 run_queries.py --query Q1_dependency --format E

    # Run all queries for specific format
    python3 run_queries.py --format E

    # Run specific query across all formats
    python3 run_queries.py --query Q1_dependency

    # Run all queries across all formats
    python3 run_queries.py --all
"""

import argparse
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from benchmark.queries.query_runner import QueryRunner


def main():
    parser = argparse.ArgumentParser(
        description='Run graph queries using Claude CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test single query with Format E (most efficient)
  python3 run_queries.py --query Q1_dependency --format E

  # Test all queries with Format E
  python3 run_queries.py --format E

  # Test Q1 across all formats (compare comprehension)
  python3 run_queries.py --query Q1_dependency

  # Full test suite (all queries × all formats)
  python3 run_queries.py --all

Available Queries:
  Q1_dependency   - What does NavCalculateRoute depend on?
  Q2_impact       - What breaks if I remove DashReceiveInput?
  Q3_flow_trace   - Trace flow from UrbanDriver to Passenger
  Q4_module_reqs  - What requirements does NavigationModule satisfy?
  Q5_rename       - Rename NavCalculateRoute to ComputeOptimalRoute
  Q6_create       - Add new function ValidateDestination
  Q7_delete       - Check if safe to remove EnergyReportStatus
  Q8_validation   - Validate entire graph against ontology rules

Available Formats:
  A - Flat JSON (baseline, verbose)
  D - GraphV3+ Markdown (human-readable)
  E - GraphV3+ Compact (most efficient)
  F - Python+Markdown pseudo-code (developer-friendly)
        """
    )

    parser.add_argument(
        '--query',
        type=str,
        help='Query ID to run (e.g., Q1_dependency)'
    )

    parser.add_argument(
        '--format',
        type=str,
        choices=['A', 'D', 'E', 'F'],
        help='Format to test (A, D, E, F - B and C removed)'
    )

    parser.add_argument(
        '--all',
        action='store_true',
        help='Run all queries across all formats'
    )

    parser.add_argument(
        '--save',
        action='store_true',
        default=True,
        help='Save results to file (default: True)'
    )

    parser.add_argument(
        '--model',
        type=str,
        choices=['claude', 'haiku-4.5', 'sonnet-4.5', 'local'],
        default='claude',
        help='Model to use: claude (default), haiku-4.5, sonnet-4.5, or local (http://192.168.78.202:1234/v1/)'
    )

    args = parser.parse_args()

    # Initialize runner
    print("Initializing query runner...")
    runner = QueryRunner(model=args.model)

    available_queries = list(runner.queries.keys())

    # Validate query ID if provided
    if args.query and args.query not in available_queries:
        print(f"Error: Unknown query '{args.query}'")
        print(f"Available queries: {', '.join(available_queries)}")
        sys.exit(1)

    # Determine what to run
    if args.all:
        # Run everything
        print("\n" + "=" * 70)
        print("Running FULL TEST SUITE")
        print("=" * 70)
        print(f"Queries: {len(available_queries)}")
        print(f"Formats: 4 (A, D, E, F)")
        print(f"Total tests: {len(available_queries) * 4}")
        print("=" * 70)
        print()

        results = runner.run_all_queries()

    elif args.query and args.format:
        # Single query, single format
        print("\n" + "=" * 70)
        print(f"Testing: {args.query} with Format {args.format}")
        print("=" * 70)
        print()

        result = runner.run_query(args.query, args.format)

        # Display result
        print("\n" + "-" * 70)
        print("Result:")
        print("-" * 70)
        print(f"Query: {result['query_id']}")
        print(f"Format: {result['format']}")
        print(f"Input tokens: {result['input_tokens']}")
        print(f"Output tokens: {result['output_tokens']}")
        print(f"Total tokens: {result['total_tokens']}")
        print(f"Response time: {result['response_time_sec']}s")
        print(f"Success: {'✓' if result['success'] else '✗'}")
        print()
        print("Response:")
        print(result['response'])
        print()

    elif args.query:
        # Single query, all formats
        print("\n" + "=" * 70)
        print(f"Testing: {args.query} across ALL formats")
        print("=" * 70)
        print()

        for format_name in ['A', 'D', 'E', 'F']:
            print(f"Format {format_name}...", end=" ", flush=True)
            result = runner.run_query(args.query, format_name)

            if result['success']:
                print(f"✓ {result['total_tokens']} tokens, {result['response_time_sec']}s")
            else:
                print(f"✗ {result['response']}")

    elif args.format:
        # All queries, single format
        print("\n" + "=" * 70)
        print(f"Testing: ALL queries with Format {args.format}")
        print("=" * 70)
        print()

        for query_id in available_queries:
            print(f"{query_id}...", end=" ", flush=True)
            result = runner.run_query(query_id, args.format)

            if result['success']:
                print(f"✓ {result['total_tokens']} tokens")
            else:
                print(f"✗ {result['response']}")

    else:
        parser.print_help()
        sys.exit(1)

    # Save results
    if args.save and runner.results:
        print("\n" + "=" * 70)
        print("Saving Results")
        print("=" * 70)

        runner.save_results()
        print("  ✓ Saved metrics to benchmark/results/metrics/query_results.json")

        runner.save_query_report()
        # Note: actual filename printed by save_query_report()

        print()


if __name__ == "__main__":
    main()
