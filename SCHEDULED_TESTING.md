# Scheduled Testing & Visualization Guide

This guide explains how to run all-day scheduled benchmarks and visualize the aggregated results to flatten network variability.

## Overview

The scheduled testing framework runs query benchmarks at regular intervals (every 2 hours by default) to gather statistically significant data. By aggregating 12 iterations over 24 hours, we can flatten out network traffic issues and random response time variations.

## Components

### 1. Query Runner with 120s Timeout
- **File:** `benchmark/queries/query_runner.py`
- **Timeout:** 120 seconds (increased from 60s)
- **Purpose:** Execute individual queries against serialized graphs

### 2. Scheduled Benchmark Runner
- **File:** `run_scheduled_benchmark.py`
- **Purpose:** Run benchmarks at 2-hour intervals throughout the day
- **Output:** Timestamped result files in `benchmark/results/scheduled/`

### 3. Results Visualizer
- **File:** `visualize_results.py`
- **Purpose:** Generate charts and statistics from aggregated results
- **Output:** Charts in `benchmark/results/charts/`

## Usage

### Quick Start: Run All-Day Scheduled Tests

```bash
# Default: 12 iterations at 2-hour intervals (24 hours total)
python3 run_scheduled_benchmark.py
```

This will:
1. Run the first iteration immediately
2. Wait 2 hours
3. Run the next iteration
4. Repeat for 12 total iterations (24 hours)
5. Save timestamped results to `benchmark/results/scheduled/`

### Custom Scheduling

```bash
# Run 6 iterations at 3-hour intervals (18 hours total)
python3 run_scheduled_benchmark.py --iterations 6 --interval 3

# Run 24 iterations at 1-hour intervals (24 hours total)
python3 run_scheduled_benchmark.py --iterations 24 --interval 1
```

### Parameters

- `--iterations N`: Number of iterations to run (default: 12)
- `--interval H`: Hours between iterations (default: 2)
- `--mode {schedule,sleep}`: Scheduling mode (default: sleep)
  - `sleep`: Uses `time.sleep()` - simple and reliable
  - `schedule`: Uses `schedule` library - requires `pip install schedule`

### Generate Visualizations

After collecting scheduled results, generate charts and statistics:

```bash
python3 visualize_results.py
```

This creates:
- `response_times_by_format.png` - Average response times with error bars
- `token_usage_by_format.png` - Token efficiency comparison
- `success_rate_by_format.png` - Query success rates
- `response_time_distribution.png` - Box plots showing variance
- `query_complexity_comparison.png` - Performance across query types
- `network_variability.png` - Network consistency metrics (coefficient of variation)
- `aggregated_summary.md` - Statistical summary report

### Custom Results Directory

```bash
# Visualize results from custom directory
python3 visualize_results.py --results-dir path/to/results
```

## Workflow Example

### Full 24-Hour Test Cycle

```bash
# IMPORTANT: Activate virtual environment first!
source venv/bin/activate

# Step 1: Start scheduled testing in background
nohup python3 run_scheduled_benchmark.py > benchmark_log.txt 2>&1 &

# You'll see output like: [1] 46100
# Note this process ID in case you need to stop it later

# Step 2: Monitor progress in real-time
tail -f benchmark_log.txt

# Press Ctrl+C to exit tail (doesn't stop the background process)

# Step 3: After completion (24 hours), generate visualizations
python3 visualize_results.py

# Step 4: View results
open benchmark/results/charts/aggregated_summary.md

# Optional: Stop the background process if needed
# kill <process_id>  # e.g., kill 46100
```

**Common Mistakes to Avoid:**
- ❌ `python3 nohup python3 run_scheduled...` (extra python3)
- ❌ Running without activating venv first
- ✅ `nohup python3 run_scheduled...` (correct)

### Quick Test (3 iterations for validation)

```bash
# Run 3 iterations at 5-minute intervals for quick testing
python3 run_scheduled_benchmark.py --iterations 3 --interval 0.083  # 0.083 hours = 5 minutes

# Generate visualizations
python3 visualize_results.py
```

## Output Structure

```
benchmark/results/
├── scheduled/                       # Timestamped iteration results
│   ├── iteration_01_20251017_100000.json
│   ├── iteration_02_20251017_120000.json
│   └── ...
└── charts/                          # Generated visualizations
    ├── response_times_by_format.png
    ├── token_usage_by_format.png
    ├── success_rate_by_format.png
    ├── response_time_distribution.png
    ├── query_complexity_comparison.png
    ├── network_variability.png
    └── aggregated_summary.md
```

## Statistical Aggregation

Each iteration result file contains:

```json
{
  "iteration": 1,
  "timestamp": "20251017_100000",
  "elapsed_hours": 0.0,
  "results": [
    {
      "query_id": "Q1_dependency",
      "format": "E",
      "response_time_sec": 8.5,
      "total_tokens": 2494,
      "success": true,
      ...
    }
  ]
}
```

The visualizer aggregates across all iterations to calculate:
- **Mean** - Average value
- **Standard Deviation** - Variance measure
- **Min/Max** - Range of values
- **Coefficient of Variation** - Relative variability (std/mean)

## Network Variability Flattening

By running 4 formats × 8 queries = 32 tests per iteration, repeated 12 times over 24 hours (384 total tests), we achieve:

1. **Temporal distribution** - Tests run across different times of day
2. **Network condition variance** - Captures varying network loads
3. **Statistical significance** - Large sample size reduces random effects
4. **Outlier identification** - Box plots show distribution shape

The coefficient of variation chart specifically shows how consistent response times are, with lower values indicating better reliability.

## Dependencies

Required Python packages:

```bash
# Core dependencies (already installed)
pip install tiktoken

# For visualization
pip install matplotlib numpy

# Optional: for schedule-based mode
pip install schedule
```

## Troubleshooting

### Issue: "claude command not found"
**Solution:** Install Claude CLI or use manual testing mode

### Issue: "matplotlib not found"
**Solution:** `pip install matplotlib`

### Issue: "No iteration data found"
**Solution:** Run `run_scheduled_benchmark.py` first to collect data

### Issue: Schedule runs don't execute
**Solution:**
- Ensure script is running in foreground or background process
- Check that `run_queries.py` is executable and working
- Verify Claude CLI is installed and accessible

## Advanced Usage

### Combining with Manual Testing

```bash
# Run single query manually to verify setup
python3 run_queries.py --query Q1_dependency --format E

# Then run scheduled tests
python3 run_scheduled_benchmark.py
```

### Analyzing Specific Time Periods

```bash
# Move subset of iterations to separate directory
mkdir benchmark/results/night_tests
cp benchmark/results/scheduled/iteration_0[7-9]_*.json benchmark/results/night_tests/

# Visualize only night-time tests
python3 visualize_results.py --results-dir benchmark/results/night_tests
```

## Expected Results

With 12 iterations over 24 hours:

- **Total tests:** 384 (4 formats × 8 queries × 12 iterations)
- **Duration:** 24 hours
- **Data points per (format, query):** 12 samples
- **Statistical power:** Sufficient to detect 20% performance differences with 95% confidence

**Note:** Format C (Hybrid JSON) has been removed from testing as it consistently underperformed Format B by 20-33% in token efficiency.

Charts will show:
- Error bars representing ±1 standard deviation
- Box plots showing median, quartiles, and outliers
- Coefficient of variation typically 10-30% (lower is better)

## References

- [QUERY_TESTING.md](QUERY_TESTING.md) - Single query execution guide
- [benchmark/queries/concrete_queries.json](benchmark/queries/concrete_queries.json) - Query definitions
- [ontology_schema.json](ontology_schema.json) - Graph schema reference
