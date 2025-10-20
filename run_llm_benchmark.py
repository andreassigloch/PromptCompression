#!/usr/bin/env python3
"""
LLM Model Comparison Benchmark

Author: andreas@siglochconsulting

Runs comprehensive benchmark across multiple LLM models:
- Claude Haiku 4.5
- Claude Sonnet 4.5
- Local LLM (http://192.168.78.202:1234/v1/)

Tests all queries from concrete_queries.json across formats A, D, E
to compare model performance, accuracy, and token efficiency.

Usage:
    python3 run_llm_benchmark.py
    python3 run_llm_benchmark.py --formats E  # Test only Format E
    python3 run_llm_benchmark.py --models haiku-4.5 sonnet-4.5  # Specific models
"""

import argparse
import sys
import time
from pathlib import Path
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from benchmark.queries.query_runner import QueryRunner


def main():
    parser = argparse.ArgumentParser(
        description='Run LLM model comparison benchmark',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Full benchmark (all models, all formats, all queries)
  python3 run_llm_benchmark.py

  # Test only Format E (most efficient)
  python3 run_llm_benchmark.py --formats E

  # Test specific models
  python3 run_llm_benchmark.py --models haiku-4.5 sonnet-4.5

  # Test specific query
  python3 run_llm_benchmark.py --query Q1_dependency

Models:
  haiku-4.5  - Claude Haiku 4.5 (fast, cost-effective)
  sonnet-4.5 - Claude Sonnet 4.5 (balanced)
  local      - Local LLM at http://192.168.78.202:1234/v1/

Formats:
  A - Flat JSON (verbose baseline)
  D - GraphV3+ Markdown (human-readable)
  E - GraphV3+ Compact (most efficient)
        """
    )

    parser.add_argument(
        '--models',
        nargs='+',
        choices=['haiku-4.5', 'sonnet-4.5', 'local'],
        default=['haiku-4.5', 'sonnet-4.5', 'local'],
        help='Models to test (default: all)'
    )

    parser.add_argument(
        '--formats',
        nargs='+',
        choices=['A', 'D', 'E'],
        default=['A', 'D', 'E'],
        help='Formats to test (default: all)'
    )

    parser.add_argument(
        '--query',
        type=str,
        help='Test only specific query (e.g., Q1_dependency)'
    )

    parser.add_argument(
        '--no-save',
        action='store_true',
        help='Do not save results to file'
    )

    args = parser.parse_args()

    # Banner
    print("=" * 80)
    print("LLM MODEL COMPARISON BENCHMARK")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print(f"Models: {', '.join(args.models)}")
    print(f"Formats: {', '.join(args.formats)}")
    if args.query:
        print(f"Query: {args.query}")
    else:
        print("Queries: ALL")
    print()

    # Calculate total tests
    runner_temp = QueryRunner()
    available_queries = list(runner_temp.queries.keys())
    queries_to_test = [args.query] if args.query else available_queries

    total_tests = len(args.models) * len(args.formats) * len(queries_to_test)
    print(f"Total tests: {total_tests}")
    print("=" * 80)
    print()

    # Run benchmarks for each model
    current_test = 0
    all_results = []

    for model in args.models:
        print()
        print("=" * 80)
        print(f"MODEL: {model.upper()}")
        print("=" * 80)
        print()

        # Initialize runner for this model
        runner = QueryRunner(model=model)

        # Run tests
        if args.query:
            # Single query, all formats
            for format_name in args.formats:
                current_test += 1
                progress = f"[{current_test}/{total_tests}]"
                print(f"{progress} Query: {args.query}, Format: {format_name}...", end=" ", flush=True)

                result = runner.run_query(args.query, format_name)
                all_results.append(result)

                if result['success']:
                    print(f"✓ {result['total_tokens']} tokens, {result['response_time_sec']}s")
                else:
                    print(f"✗ {result['response'][:50]}...")

        else:
            # All queries, all formats
            for query_id in queries_to_test:
                query_type = runner.queries[query_id]['type']
                print(f"Query: {query_id} ({query_type})")
                print("-" * 80)

                for format_name in args.formats:
                    current_test += 1
                    progress = f"[{current_test}/{total_tests}]"
                    print(f"  {progress} Format {format_name}...", end=" ", flush=True)

                    result = runner.run_query(query_id, format_name)
                    all_results.append(result)

                    if result['success']:
                        print(f"✓ {result['total_tokens']} tokens, {result['response_time_sec']}s")
                    else:
                        print(f"✗ {result['response'][:50]}...")

                print()

        # Save intermediate results for this model
        if not args.no_save:
            model_safe_name = model.replace('.', '_')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            runner.results = all_results  # Update with all results so far
            runner.save_results(f"benchmark/results/metrics/llm_benchmark_{model_safe_name}_{timestamp}.json")
            print(f"\n  ✓ Saved intermediate results for {model}")

    # Final summary
    print()
    print("=" * 80)
    print("BENCHMARK COMPLETE")
    print("=" * 80)
    print()

    # Generate comparison summary
    print("Summary by Model:")
    print("-" * 80)

    for model in args.models:
        model_results = [r for r in all_results if r['model'] == model]
        if model_results:
            successful = len([r for r in model_results if r['success']])
            total = len(model_results)
            avg_time = sum(r['response_time_sec'] for r in model_results) / total
            avg_tokens = sum(r['total_tokens'] for r in model_results if r['success']) / max(successful, 1)

            print(f"{model:15} | Success: {successful:3}/{total:3} ({100*successful/total:5.1f}%) | "
                  f"Avg Time: {avg_time:6.2f}s | Avg Tokens: {avg_tokens:7.0f}")

    print()

    # Save consolidated results
    if not args.no_save:
        print("Saving consolidated results...")

        # Create a final runner just for saving
        final_runner = QueryRunner()
        final_runner.results = all_results

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        final_runner.save_results(f"benchmark/results/metrics/llm_benchmark_consolidated_{timestamp}.json")
        print(f"  ✓ Saved to benchmark/results/metrics/llm_benchmark_consolidated_{timestamp}.json")

        final_runner.save_query_report(f"benchmark/results/reports/llm_benchmark_comparison_{timestamp}.md")
        print(f"  ✓ Report saved")

    print()
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()


if __name__ == "__main__":
    main()
