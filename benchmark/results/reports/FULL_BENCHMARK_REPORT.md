# LLM Benchmark Results - Full Report

**Date:** October 20, 2025
**Duration:** ~73 minutes (09:40 - 10:53)
**Total Tests:** 108 (3 models × 3 formats × 12 queries)

## Executive Summary

This comprehensive benchmark evaluated three LLM models across three graph serialization formats:

- **Models:** Claude Haiku 4.5, Claude Sonnet 4.5, Local LLM
- **Formats:** A (JSON), D (Markdown), E (Compact)
- **Queries:** 12 different query types testing various graph operations

### Overall Results

| Metric | Value |
|--------|-------|
| **Total Tests** | 108 |
| **Successful** | 93 (86.1%) |
| **Failed** | 15 (13.9%) |
| **Total Runtime** | ~73 minutes |

---

## Model Performance Comparison

### Success Rates

| Model | Success Rate | Successful Tests | Failed Tests |
|-------|--------------|------------------|--------------|
| **Sonnet 4.5** | **94.4%** | 34/36 | 2 |
| **Haiku 4.5** | **91.7%** | 33/36 | 3 |
| **Local LLM** | **72.2%** | 26/36 | 10 |

**Key Finding:** Claude models significantly outperform the local LLM, with Sonnet 4.5 achieving the highest success rate.

### Response Time Performance

| Model | Avg Time | Min Time | Max Time | Std Dev |
|-------|----------|----------|----------|---------|
| **Sonnet 4.5** | **19.2s** | 7.0s | 52.5s | 10.1s |
| **Haiku 4.5** | **19.7s** | 7.9s | 47.4s | 11.8s |
| **Local LLM** | **55.5s** | 26.8s | 96.6s | 23.9s |

**Key Finding:** Claude models are ~3× faster than the local LLM. Sonnet 4.5 is marginally faster than Haiku 4.5.

### Efficiency Score

*(Success Rate / Response Time) × 1000*

| Model | Efficiency Score |
|-------|-----------------|
| **Sonnet 4.5** | **49.2** |
| **Haiku 4.5** | **46.6** |
| **Local LLM** | **13.0** |

**Key Finding:** Sonnet 4.5 offers the best balance of accuracy and speed.

---

## Format Performance Comparison

### Success Rates by Format

| Format | Description | Success Rate | Avg Input Tokens |
|--------|-------------|--------------|------------------|
| **D** | Markdown | **91.7%** | 2,403 |
| **E** | Compact | **91.7%** | 2,396 |
| **A** | JSON | **75.0%** | 7,138 |

**Key Finding:** Compact formats (D, E) significantly outperform verbose JSON (A) in both success rate and token efficiency.

### Response Time by Format

| Format | Avg Time | Min Time | Max Time |
|--------|----------|----------|----------|
| **D** | **25.0s** | 7.9s | 53.3s |
| **E** | **25.8s** | 7.0s | 54.1s |
| **A** | **39.6s** | 8.9s | 96.6s |

**Key Finding:** Format A (JSON) is ~60% slower than formats D and E.

### Token Efficiency

| Format | Input Tokens | Output Tokens | Total Tokens |
|--------|--------------|---------------|--------------|
| **E** | **2,396** | 309 | **2,704** |
| **D** | **2,403** | 392 | **2,795** |
| **A** | **7,138** | 325 | **7,463** |

**Key Finding:** Format E is 66% more token-efficient than Format A (2,704 vs 7,463 tokens).

---

## Query Performance Analysis

### Success Rate by Query Type

| Query | Success Rate | Status |
|-------|--------------|--------|
| Q1_dependency | 100% | ✓ Perfect |
| Q2_impact | 100% | ✓ Perfect |
| Q3_flow_trace | 100% | ✓ Perfect |
| Q4_module_requirements | 100% | ✓ Perfect |
| Q5_rename_optimized | 100% | ✓ Perfect |
| Q6_create_optimized | 100% | ✓ Perfect |
| Q7a_safety_check | 100% | ✓ Perfect |
| Q7b_delete_execution | 100% | ✓ Perfect |
| Q7_delete | 77.8% | ⚠ Issues |
| Q8_validation | 66.7% | ⚠ Issues |
| **Q5_rename** | **44.4%** | ❌ Major Issues |
| **Q6_create** | **44.4%** | ❌ Major Issues |

### Problem Queries

**Q5_rename and Q6_create** (non-optimized versions):
- **Root Cause:** Request complete graph regeneration (~7,000+ output tokens)
- **Symptoms:** Timeouts and errors, especially with Format A
- **Solution:** Use optimized versions (Q5_rename_optimized, Q6_create_optimized)
- **Impact:** Optimized versions achieve 100% success rate

**Q8_validation:**
- **Issue:** Complex validation across all ontology rules
- **Local LLM:** Timed out on all formats
- **Claude models:** Successful on most tests

---

## Model × Format Detailed Analysis

### Success Rate Heatmap

|  | Format A | Format D | Format E |
|--|----------|----------|----------|
| **Haiku 4.5** | 75.0% | 100% | 100% |
| **Sonnet 4.5** | 83.3% | 100% | 100% |
| **Local** | 66.7% | 75.0% | 75.0% |

**Key Findings:**
- Formats D and E achieve 100% success with Claude models
- Format A causes issues across all models
- Local LLM struggles even with optimized formats

### Response Time by Model and Format

|  | Format A | Format D | Format E |
|--|----------|----------|----------|
| **Haiku 4.5** | 16.6s | 21.6s | 20.3s |
| **Sonnet 4.5** | 20.8s | 18.5s | 18.3s |
| **Local** | 89.8s | 38.0s | 44.4s |

**Key Findings:**
- Local LLM is 4-5× slower with Format A
- Claude models maintain consistent performance across formats
- Format E is fastest for Claude models

---

## Failure Analysis

### Total Failures: 15

**By Model:**
- Local LLM: 10 failures (66.7% of all failures)
- Haiku 4.5: 3 failures
- Sonnet 4.5: 2 failures

**By Format:**
- Format A: 9 failures (60% of all failures)
- Format D: 3 failures
- Format E: 3 failures

**By Query:**
- Q5_rename: 5 failures
- Q6_create: 5 failures
- Q8_validation: 3 failures
- Q7_delete: 2 failures

### Failure Types

1. **Timeouts (12 failures):**
   - Primarily on Q5_rename, Q6_create, Q8_validation
   - Local LLM affected most (10 timeouts)
   - Format A caused most issues

2. **Errors (3 failures):**
   - Haiku 4.5 with Format A on Q5_rename, Q6_create, Q7_delete
   - Claude CLI returned error code 1
   - Likely due to large output expectations

---

## Cost-Benefit Analysis

### Model Recommendations

**For Production:**
- **Sonnet 4.5** - Best accuracy (94.4%), fast (19.2s), reliable
- Use with Format E or D for optimal token efficiency

**For Development/Testing:**
- **Haiku 4.5** - Nearly as good (91.7%), cost-effective
- Slightly slower but significantly cheaper than Sonnet

**For Offline/Private:**
- **Local LLM** - Acceptable for basic queries (72.2%)
- 3× slower, avoid complex validation queries
- Suitable for Q1-Q4 (100% success on these)

### Format Recommendations

**Primary:** Format E (Compact)
- Best token efficiency (2,396 input tokens)
- 100% success with Claude models
- Fastest overall performance

**Alternative:** Format D (Markdown)
- Slightly more tokens but human-readable
- 100% success with Claude models
- Good for debugging

**Avoid:** Format A (JSON)
- 3× more tokens (7,138 vs 2,396)
- Lower success rate (75%)
- Slower performance (39.6s avg)

---

## Benchmarking Insights

### What Works Well

✓ Simple queries (Q1-Q4): 100% success across all models
✓ Optimized queries: Diff-based approach eliminates timeouts
✓ Compact formats (D, E): Consistent performance
✓ Claude models: Reliable and fast

### What Needs Improvement

⚠ Non-optimized modification queries (Q5, Q6): Use optimized versions
⚠ Format A: Consider removing from standard test suite
⚠ Local LLM on complex queries: Needs optimization or timeout increase
⚠ Validation queries (Q8): May need simplification

---

## Recommendations

### Immediate Actions

1. **Always use optimized query variants** for modifications (Q5_rename_optimized, Q6_create_optimized)
2. **Default to Format E** for production workloads
3. **Use Sonnet 4.5** for critical accuracy needs
4. **Use Haiku 4.5** for cost-sensitive applications

### Future Improvements

1. **Increase timeout** for local LLM on complex queries (from 120s to 180s)
2. **Split Q8_validation** into smaller, focused validation queries
3. **Phase out Format A** from standard benchmark suite
4. **Optimize local LLM** prompts for better performance

### Testing Strategy

- **Quick validation:** Run Q1-Q4 with Format E on Haiku 4.5 (~48 seconds)
- **Full validation:** All optimized queries with Format E on Sonnet 4.5 (~4 minutes)
- **Comprehensive:** Current full suite (1 hour 13 minutes for all 3 models)

---

## Technical Details

### Test Environment

- **Test Date:** 2025-10-20
- **Graph:** G1 (50 nodes, 130 relationships)
- **Models:**
  - Haiku 4.5: `claude-haiku-4-5-20251001`
  - Sonnet 4.5: `claude-sonnet-4-5-20250929`
  - Local: `http://192.168.78.202:1234/v1/`
- **Timeout:** 120 seconds per query

### Output Files

- Consolidated results: `llm_benchmark_consolidated_20251020_105342.json`
- Comparison report: `llm_benchmark_comparison_20251020_105342.md`
- Charts: `llm_benchmark_charts.png`, `llm_benchmark_detailed_charts.png`
- Analysis script: `analyze_benchmark_results.py`

---

## Conclusion

This comprehensive benchmark demonstrates that:

1. **Claude Sonnet 4.5** is the optimal choice for production (94.4% success, 19.2s avg)
2. **Format E (Compact)** offers the best balance of efficiency and reliability
3. **Optimized queries** are essential for modification operations
4. **Local LLM** is viable for basic queries but struggles with complex tasks

The benchmark framework successfully evaluated 108 test cases across multiple dimensions, providing clear guidance for model and format selection in production systems.

---

*Generated: October 20, 2025*
*Analysis by: analyze_benchmark_results.py*
*Benchmark by: run_llm_benchmark.py*
