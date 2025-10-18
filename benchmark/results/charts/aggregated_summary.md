# Aggregated Benchmark Results

**Total Iterations:** 7

## Summary by Format

| Format | Avg Response Time (s) | Avg Total Tokens | Success Rate | Queries Tested |
|--------|----------------------|------------------|--------------|----------------|
| A | 56.59 ± 39.32 | 7822 | 75.0% | 8 |
| B | 50.43 ± 38.06 | 5269 | 91.1% | 8 |
| D | 36.23 ± 26.32 | 3164 | 100.0% | 8 |
| E | 39.14 ± 22.87 | 3096 | 100.0% | 8 |

## Key Findings

- **Most Token-Efficient:** Format E (3096 avg tokens)
- **Fastest Response:** Format D (36.23s avg)
- **Highest Success Rate:** Format D (100.0%)

## Generated Charts

The following visualizations have been generated in `benchmark/results/charts/`:

1. `response_times_by_format.png` - Average response times with error bars
2. `token_usage_by_format.png` - Token efficiency comparison
3. `success_rate_by_format.png` - Query success rates
4. `response_time_distribution.png` - Box plots showing variance
5. `query_complexity_comparison.png` - Performance across different query types
6. `network_variability.png` - Network consistency metrics