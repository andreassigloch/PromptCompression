#!/usr/bin/env python3
"""
Scheduled Benchmark Runner - Runs tests every 2 hours for statistical aggregation

Author: andreas@siglochconsulting

This script runs query benchmarks at 2-hour intervals throughout the day
to flatten network variability and gather statistically significant data.
"""

import json
import subprocess
import time
from datetime import datetime
from pathlib import Path
import sys

# schedule is optional - only needed for schedule mode
try:
    import schedule
    HAS_SCHEDULE = True
except ImportError:
    HAS_SCHEDULE = False

# Track execution state
iteration_count = 0
start_time = None
results_dir = Path("benchmark/results/scheduled")


def run_benchmark_iteration():
    """Execute a single benchmark iteration"""
    global iteration_count, start_time

    if start_time is None:
        start_time = datetime.now()

    iteration_count += 1
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    print("=" * 70)
    print(f"Scheduled Benchmark Iteration #{iteration_count}")
    print(f"Timestamp: {timestamp}")
    print("=" * 70)
    print()

    # Run the full query test suite
    try:
        result = subprocess.run(
            ["python3", "run_queries.py", "--all"],
            capture_output=True,
            text=True,
            timeout=7200  # 2 hours max for entire run
        )

        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)

        # Copy results to timestamped file
        results_dir.mkdir(parents=True, exist_ok=True)

        source_file = Path("benchmark/results/metrics/query_results.json")
        if source_file.exists():
            target_file = results_dir / f"iteration_{iteration_count:02d}_{timestamp}.json"
            with open(source_file, 'r') as src:
                data = json.load(src)

            # Add metadata
            data_with_meta = {
                "iteration": iteration_count,
                "timestamp": timestamp,
                "elapsed_hours": (datetime.now() - start_time).total_seconds() / 3600,
                "results": data
            }

            with open(target_file, 'w') as tgt:
                json.dump(data_with_meta, tgt, indent=2)

            print(f"\nResults saved to: {target_file}")
        else:
            print(f"\nWARNING: Results file not found at {source_file}")

        print(f"\nIteration #{iteration_count} completed at {datetime.now()}")
        print(f"Next iteration in 2 hours\n")

    except subprocess.TimeoutExpired:
        print(f"\nERROR: Iteration #{iteration_count} exceeded 2-hour timeout")
    except Exception as e:
        print(f"\nERROR in iteration #{iteration_count}: {str(e)}")


def run_all_day_schedule():
    """
    Run benchmarks every 2 hours for 24 hours (12 iterations total)
    """
    print("=" * 70)
    print("Scheduled Benchmark Runner - All-Day Testing")
    print("=" * 70)
    print()
    print("Configuration:")
    print("  Interval: 2 hours")
    print("  Duration: 24 hours (12 iterations)")
    print("  Query timeout: 120 seconds")
    print(f"  Results directory: {results_dir}")
    print()
    print(f"Start time: {datetime.now()}")
    print()

    # Run first iteration immediately
    run_benchmark_iteration()

    # Schedule subsequent runs every 2 hours
    schedule.every(2).hours.do(run_benchmark_iteration)

    # Run for 24 hours
    end_time = time.time() + (24 * 60 * 60)

    while time.time() < end_time:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

    print("=" * 70)
    print("Scheduled Benchmark Complete")
    print(f"Total iterations: {iteration_count}")
    print(f"End time: {datetime.now()}")
    print("=" * 70)


def run_n_iterations(n: int = 12, interval_hours: int = 2):
    """
    Run N iterations with specified interval

    Args:
        n: Number of iterations to run
        interval_hours: Hours between iterations
    """
    print("=" * 70)
    print("Scheduled Benchmark Runner")
    print("=" * 70)
    print()
    print("Configuration:")
    print(f"  Iterations: {n}")
    print(f"  Interval: {interval_hours} hours")
    print(f"  Total duration: {n * interval_hours} hours")
    print(f"  Query timeout: 120 seconds")
    print(f"  Results directory: {results_dir}")
    print()
    print(f"Start time: {datetime.now()}")
    print()

    for i in range(n):
        run_benchmark_iteration()

        # Wait for next iteration (except on last one)
        if i < n - 1:
            wait_seconds = interval_hours * 60 * 60
            next_run = datetime.now().timestamp() + wait_seconds
            print(f"Waiting {interval_hours} hours until next iteration...")
            print(f"Next run scheduled for: {datetime.fromtimestamp(next_run)}")
            print()
            time.sleep(wait_seconds)

    print("=" * 70)
    print("Scheduled Benchmark Complete")
    print(f"Total iterations: {iteration_count}")
    print(f"End time: {datetime.now()}")
    print("=" * 70)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Run query benchmarks on a schedule for statistical aggregation"
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=12,
        help="Number of iterations to run (default: 12)"
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=2,
        help="Hours between iterations (default: 2)"
    )
    parser.add_argument(
        "--mode",
        choices=['schedule', 'sleep'],
        default='sleep',
        help="Scheduling mode: 'schedule' uses schedule library, 'sleep' uses time.sleep (default: sleep)"
    )

    args = parser.parse_args()

    # Check for required package
    if not HAS_SCHEDULE and args.mode == 'schedule':
        print("WARNING: 'schedule' library not found. Using sleep-based mode.")
        print("Install with: pip install schedule")
        args.mode = 'sleep'

    if args.mode == 'schedule':
        run_all_day_schedule()
    else:
        run_n_iterations(n=args.iterations, interval_hours=args.interval)
