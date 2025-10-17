# Graph Serialization Benchmark

Automated benchmark framework for evaluating graph serialization formats optimized for LLM token efficiency.

## Overview

This benchmark evaluates 5 different serialization formats (A-E) across 3 graph sizes (50, 100, 200 nodes) to identify the optimal format for representing systems engineering ontology graphs to LLMs.

**Primary Goal**: Minimize tokens per node while maintaining readability and queryability.

## Format Variants

### Format A: Flat JSON (Baseline)
- Full properties with 2-char type codes
- All nodes, then all edges
- No optimization
- **Expected**: ~15-18 tokens/node

### Format B: Minimal JSON
- Abbreviated keys (`n`, `i`, `d`, `e`)
- 2-char type codes
- Eliminated redundant properties
- **Expected**: ~12-14 tokens/node

### Format C: Hybrid JSON
- Separate nesting section for `isNesting: true` relationships
- Flat edges for non-nesting
- Optimizes 1:n relationships
- **Expected**: ~10-13 tokens/node

### Format D: GraphV3+ Markdown
- Human-readable markdown format
- Grouped by node type
- Inline relationship notation
- **Expected**: ~8-10 tokens/node

### Format E: GraphV3+ Compact
- Ultra-compact pipe-separated format
- Arrow operators for relationships
- Minimal whitespace
- **Expected**: ~5-7 tokens/node

## Test Graphs

- **G1**: 50 nodes, 20% nesting relationships (simple)
- **G2**: 100 nodes, 40% nesting relationships (medium)
- **G3**: 200 nodes, 60% nesting relationships (complex)

All graphs generated from [UrbanMobilityVehicle-2.json](../UrbanMobilityVehicle-2.json) and extended to meet ontology compliance rules.

## Quick Start

### 1. Setup Python Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Benchmark

```bash
python run_benchmark.py
```

### 3. View Results

Results are saved to:
- **Metrics**: `benchmark/results/metrics/benchmark_results.json`
- **Serialized graphs**: `benchmark/results/serialized/`
- **Summary report**: `benchmark/results/reports/summary.md`

## Project Structure

```
benchmark/
├── core/
│   ├── semantic_id.py          # Semantic ID generator
│   ├── token_counter.py        # Token counting utility
│   └── benchmark_runner.py     # Benchmark orchestration
├── formats/
│   ├── base_serializer.py      # Abstract base class
│   ├── format_a_flat_json.py
│   ├── format_b_minimal_json.py
│   ├── format_c_hybrid_json.py
│   ├── format_d_graphv3_markdown.py
│   └── format_e_graphv3_compact.py
├── generators/
│   └── graph_extender.py       # Graph extension logic
├── results/
│   ├── graphs/                 # Generated test graphs
│   ├── serialized/             # Serialized outputs
│   ├── metrics/                # Benchmark metrics (JSON)
│   └── reports/                # Summary reports (Markdown)
└── config.json                 # Configuration
```

## Metrics Collected

For each format × graph combination:

| Metric | Description |
|--------|-------------|
| **total_tokens** | Total tokens in serialized graph |
| **tokens_per_node** | Average tokens per node |
| **nesting_percent** | Percentage of nesting relationships |
| **serialization_time_ms** | Time to serialize (milliseconds) |
| **serialized_size_bytes** | Size of serialized output |

## Expected Outcomes

### Hypothesis 1: Format E (Compact) wins for token efficiency
- Lowest tokens/node across all graph sizes
- ~5-7 tokens/node

### Hypothesis 2: Format D (Markdown) wins for readability
- Higher LLM comprehension scores
- Better for human-in-the-loop workflows

### Hypothesis 3: Format C (Hybrid) wins for balance
- Good token efficiency (~10-12 tokens/node)
- Maintains structured queryability
- Best round-trip fidelity

## Next Steps

1. **Run benchmark** (automated)
2. **Analyze token metrics** → Identify optimal format
3. **LLM query testing** (manual) → Test with real Claude queries
4. **Generate final report** → Document findings in [requirements.md](../requirements.md)

## Author

andreas@siglochconsulting
