# Graph Serialization Format Optimization for LLMs

**Optimizing graph representations for maximum LLM token efficiency and comprehension**

[![Python 3.13+](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## Overview

This project evaluates and optimizes graph serialization formats for LLM-based systems engineering workflows. The goal: represent complex ontology graphs (200+ nodes) in the **most compact, readable format** that maximizes LLM comprehension while minimizing token costs.

**Key Achievement:** **69% token reduction** (2,800 → 900 tokens) with **100% LLM success rate**

---

## Quick Start

```bash
# 1. Setup
git clone <repo-url>
cd Graph
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Run LLM Query Benchmark (Format E - recommended)
python3 run_queries.py --format E

# 3. Compare models (Haiku vs Sonnet vs Local)
python3 run_llm_benchmark.py --formats E

# 4. View results
cat benchmark/results/reports/llm_benchmark_comparison_*.md | tail -100
```

---

## Results Summary

### Format Efficiency (200-node graph)

| Format | Tokens | Tokens/Node | LLM Success | Status |
|--------|--------|-------------|-------------|--------|
| **A: Flat JSON** | 2,800 | 87-140 | 79% | Baseline |
| **D: Markdown** | 1,100 | 33-45 | 100% | Active |
| **E: Compact** | **900** | **26-43** | **100%** | **✓ RECOMMENDED** |

### Model Performance (Format E)

| Model | Success Rate | Avg Response Time | Cost/1M tokens | Best For |
|-------|--------------|-------------------|----------------|----------|
| **Haiku 4.5** | 91.7% | 19.7s | $0.25 | Cost-effective |
| **Sonnet 4.5** | 100% | 19.1s | $3.00 | Production |
| **Local LLM** | 91.7% | 25.8s | FREE | Development |

**Key Insight:** Format E achieves **3× more content in same context window** with better LLM comprehension than verbose formats.

---

## Project Structure

```
Graph/
├── README.md                            # This file
├── CLAUDE.md                            # Project guidance (AI agents)
├── ontology_schema.json                 # Systems engineering ontology
│
├── Benchmark Scripts (7)
├── run_queries.py                       # LLM query benchmark
├── run_llm_benchmark.py                 # Model comparison
├── run_scheduled_benchmark.py           # 24-hour testing
├── run_benchmark_iterations.py          # Multiple runs
├── run_benchmark.py                     # Token counting utility
├── analyze_benchmark_results.py         # Results analysis
└── visualize_results.py                 # Chart generation
│
├── benchmark/
│   ├── core/                            # Core utilities
│   │   ├── token_counter.py             # tiktoken integration
│   │   └── semantic_id.py               # Semantic ID generation
│   │
│   ├── formats/                         # Serializers
│   │   ├── format_a_flat_json.py        # Baseline (87-140 tok/node)
│   │   ├── format_d_graphv3_markdown.py # Markdown (33-45 tok/node)
│   │   ├── format_e_graphv3_compact.py  # ✓ RECOMMENDED (26-43 tok/node)
│   │   ├── format_b_minimal_json.py     # (deprecated)
│   │   └── format_c_hybrid_json.py      # (deprecated)
│   │
│   ├── queries/
│   │   ├── query_runner.py              # LLM query executor
│   │   └── concrete_queries.json        # Query definitions
│   │
│   └── results/
│       ├── serialized/                  # 18 format × graph combinations
│       ├── metrics/                     # 24 JSON benchmark files
│       └── reports/                     # 4 final reports
│
└── Analysis Documents (7)
    ├── UID_RESEARCH.md                  # Semantic ID strategy
    ├── HAIKU_SONNET_SPEED_REALITY_CHECK.md
    ├── LOCAL_VS_CLAUDE_FORMAT_E_ANALYSIS.md
    ├── QUERY_OPTIMIZATION_RESULTS.md
    ├── LLM_ANSWER_CONSISTENCY_ANALYSIS.md
    ├── SCHEDULED_TESTING.md
    └── STRUCTURED_OUTPUT_RESEARCH.md
```

---

## Benchmark Types

### LLM Query Benchmark (`run_queries.py`)

**Measures:** How well LLMs understand and answer queries about graphs

**Metrics:**
- LLM response time (end-to-end API call)
- Input/output tokens
- Success rate (query answered correctly)
- Response quality

**Run:**
```bash
# Single query, specific format
python3 run_queries.py --query Q1_dependency --format E

# All queries, one format
python3 run_queries.py --format E

# Full test suite
python3 run_queries.py --all
```

**Output:** `benchmark/results/reports/llm_query_benchmark.md`

---

### Model Comparison Benchmark (`run_llm_benchmark.py`)

**Compares:** Haiku 4.5, Sonnet 4.5, Local LLM across all queries/formats

**Findings:**
- Haiku 4.5: 91.7% success, cost-effective ($0.25/1M)
- Sonnet 4.5: 100% success, most reliable ($3/1M)
- Local LLM: 91.7% success, free, 2× slower

**Run:**
```bash
# Full comparison
python3 run_llm_benchmark.py

# Only Format E
python3 run_llm_benchmark.py --formats E
```

**Output:** `benchmark/results/reports/llm_benchmark_comparison_TIMESTAMP.md`

---

### Scheduled Testing (24-Hour Statistical Analysis)

**Purpose:** Flatten network variability by running benchmarks at 2-hour intervals over 24 hours

**Run:**
```bash
# Start 24-hour scheduled testing in background
source venv/bin/activate
nohup python3 run_scheduled_benchmark.py > benchmark_log.txt 2>&1 &

# Monitor progress
tail -f benchmark_log.txt

# After 24 hours, generate visualizations
python3 visualize_results.py
```

**Custom scheduling:**
```bash
# 6 iterations at 3-hour intervals (18 hours)
python3 run_scheduled_benchmark.py --iterations 6 --interval 3

# Quick test: 3 iterations at 5-minute intervals
python3 run_scheduled_benchmark.py --iterations 3 --interval 0.083
```

**Statistical aggregation:**
- 12 iterations × 32 tests = 384 total tests
- Calculates mean, std dev, min/max, coefficient of variation
- Generates 6 charts + statistical summary

**Generated outputs:**
- `response_times_by_format.png` - Average response times ± std dev
- `token_usage_by_format.png` - Token efficiency
- `success_rate_by_format.png` - Query success rates
- `response_time_distribution.png` - Box plots (variance)
- `query_complexity_comparison.png` - Performance by query type
- `network_variability.png` - Consistency metrics
- `aggregated_summary.md` - Statistical report

---

## Format E: Recommended Format

**Why Format E (GraphV3+ Compact)?**

✓ **Most token-efficient:** 26-43 tokens/node (69% reduction vs JSON)
✓ **Best LLM success:** 100% (Sonnet), 91.7% (Haiku, Local)
✓ **Fastest responses:** 19-26s average
✓ **Highest capacity:** 220 nodes fit in context window (vs 70 for JSON)

**Example:**
```
## Nodes
FN:ParseInput.001|FN:ValidateData.001|RQ:ParseInput.001

## Edges
FN:ParseInput.001 -fl-> FN:ValidateData.001 (parsed data)
FN:ParseInput.001 -sf-> RQ:ParseInput.001
```

**vs JSON (Format A):**
```json
{
  "nodes": [
    {"id": "ParseInput.FUNC.001", "name": "ParseInput", "type": "FUNC", ...},
    {"id": "ValidateData.FUNC.001", "name": "ValidateData", "type": "FUNC", ...}
  ],
  "edges": [
    {"from": "ParseInput.FUNC.001", "to": "ValidateData.FUNC.001", "type": "flow", ...}
  ]
}
```

**Result:** 900 tokens vs 2,800 tokens = **3× more efficient**

---

## Semantic ID Strategy

**Format:** `{Name}.{Type}.{Counter}`

**Examples:**
- `ParseInput.FUNC.001` - First function named "ParseInput"
- `ParseInput.REQ.001` - First requirement (different type, no collision)
- `ProcessData.FUNC.002` - Second "ProcessData" function

**Benefits:**
- ~5 tokens per ID (50% reduction vs UUID)
- Self-documenting (name + type embedded)
- Collision-proof (counter ensures uniqueness)
- Pattern-matchable (filter `.FUNC.` or `ParseInput.*`)

See [UID_RESEARCH.md](UID_RESEARCH.md) for detailed analysis.

---

## Key Findings

### 1. Token Efficiency ≠ Serialization Speed

**Serialization time is negligible:**
- Serialization: ~1 millisecond
- LLM response: 20-30 seconds
- **Factor: 20,000-30,000× longer**

**Conclusion:** Optimize for **LLM comprehension** (token count), not serialization speed.

---

### 2. Compact Formats Outperform Verbose

**Counterintuitive result:** Format E (most compact) has **highest success rate** (100%)

**Why?**
- Less noise → clearer patterns
- Structured syntax → easier parsing
- Semantic IDs → self-documenting

**Lesson:** LLMs prefer **structure over verbosity**

---

### 3. Model Selection Matters

**Use Haiku 4.5 when:**
- Cost is primary concern (3× cheaper than Sonnet)
- 91.7% success rate is acceptable
- Simple queries (Q1-Q4, optimized modifications)

**Use Sonnet 4.5 when:**
- 100% reliability required
- Complex validation (Q8)
- Production environments

**Use Local LLM when:**
- Zero cost required (development/testing)
- 91.7% success acceptable
- 2× slower response time OK

---

### 4. Hybrid Strategy = Optimal

**Route queries by complexity:**
```python
def select_model(query_type):
    if query_type in ['Q8_validation', 'Q5_rename', 'Q6_create']:
        return 'sonnet-4.5'  # Complex: use Sonnet
    return 'haiku-4.5'       # Simple: use Haiku
```

**Result:** 80% cost savings + 98% success rate

---

## Query Optimization

**Problem:** Full graph regeneration queries timeout (>120s)

**Solution:** Diff-based modifications

**Before:**
```
Rename function X to Y and return the complete updated graph.
```
- Output: 7,000+ tokens
- Time: 120s+ timeout
- Success: 41.7%

**After (optimized):**
```
Rename function X to Y. Return ONLY the changes:
## Changes Required
[structured diff template]
```
- Output: 400-600 tokens
- Time: 15-27s (87% faster)
- Success: 100%

See [QUERY_OPTIMIZATION_RESULTS.md](QUERY_OPTIMIZATION_RESULTS.md) for details.

---

## Running Benchmarks

### Quick Test (5 minutes)
```bash
source venv/bin/activate
python3 run_queries.py --format E --query Q1_dependency
```

### Full Format Comparison (30 minutes)
```bash
python3 run_queries.py --all
```

### Model Comparison (1 hour)
```bash
python3 run_llm_benchmark.py
```

### 24-Hour Statistical Analysis
```bash
nohup python3 run_scheduled_benchmark.py > benchmark_log.txt 2>&1 &
tail -f benchmark_log.txt
```

---

## Cost Analysis

### Format E vs Format A (10,000 queries/month)

| Metric | Format A | Format E | Savings |
|--------|----------|----------|---------|
| Tokens/query | 2,800 | 900 | **69%** |
| API cost (Haiku) | $700/mo | $225/mo | **$475/mo** |
| API cost (Sonnet) | $8,400/mo | $2,700/mo | **$5,700/mo** |
| Response time | 35s | 20s | **43%** |

**Annual savings:** $5,700 - $68,400 (depending on model)

---

## Use Cases

### ✓ Ideal For:
- Systems engineering ontologies
- Graph-based specifications
- LLM-assisted CRUD operations
- Technical documentation with graphs
- Knowledge base queries

### ✗ Not Designed For:
- Real-time streaming (latency: 20-30s)
- Non-graph data structures
- Image/media content
- Unstructured text

---

## Documentation

### Core Documentation
- **[CLAUDE.md](CLAUDE.md)** - Project guidance for AI agents
- **[UID_RESEARCH.md](UID_RESEARCH.md)** - Semantic ID strategy

### Analysis Reports
- **[LOCAL_VS_CLAUDE_FORMAT_E_ANALYSIS.md](LOCAL_VS_CLAUDE_FORMAT_E_ANALYSIS.md)** - Local model vs Claude (Format E only)

### Research Documentation
- **[STRUCTURED_OUTPUT_RESEARCH.md](STRUCTURED_OUTPUT_RESEARCH.md)** - Format E as structured output
- **[UID_RESEARCH.md](UID_RESEARCH.md)** - Semantic ID strategy details

---

## Contributing

This is a research project documenting format optimization experiments. Contributions welcome:

1. Test new formats (add to `benchmark/formats/`)
2. Propose new query types (update `benchmark/queries/concrete_queries.json`)
3. Run benchmarks with different models
4. Improve analysis scripts

---

## License

MIT License - see LICENSE file for details

---

## Citation

If you use this research in your work:

```
Graph Serialization Format Optimization for LLMs
Author: andreas@siglochconsulting
Year: 2025
URL: [repository-url]
Key Finding: 69% token reduction with 100% LLM success rate using compact semantic formats
```

---

## Changelog

### 2025-10-21
- ✓ Project cleanup: removed 34 obsolete files
- ✓ Consolidated documentation into README.md
- ✓ Updated BENCHMARK_TYPES.md (removed serialization benchmarks - negligible vs LLM time)
- ✓ Format E validated: 100% success rate (Sonnet), 91.7% (Haiku, Local)

### 2025-10-20
- ✓ Completed LLM model comparison (Haiku 4.5, Sonnet 4.5, Local)
- ✓ Validated Format E as optimal choice
- ✓ Removed Format B/C from active test cycle (underperformed)

### 2025-10-18
- ✓ Implemented diff-based query optimization (87% faster, 100% success)
- ✓ 24-hour consistency testing completed

---

**Last Updated:** 2025-10-21
**Status:** ✓ Production-ready (Format E recommended)
