# Benchmark Types Overview

This project contains two distinct benchmarks that measure different aspects of performance:

## 1. Serialization Benchmark (`run_benchmark.py`)

**Purpose:** Measures how efficiently different formats serialize graph data

**What it measures:**
- Token count (input tokens for LLM context)
- Tokens per node
- Serialization time (Python code execution)
- File size

**Output files:**
- `benchmark/results/metrics/benchmark_results.json`
- `benchmark/results/reports/serialization_benchmark.md` (with versioning)
- `benchmark/results/serialized/format_*_*.txt`

**Key metrics:**
- Format E: 26.83 tokens/node (most efficient)
- Serialization time: 0.76ms for 200-node graph

**Run command:**
```bash
python3 run_benchmark.py
```

---

## 2. LLM Query Benchmark (`run_queries.py`)

**Purpose:** Measures how well LLMs understand and answer queries about graphs in different formats

**What it measures:**
- LLM response time (end-to-end Claude API call)
- Input tokens (graph context)
- Output tokens (LLM response)
- Success rate (query answered correctly)
- Response quality

**Output files:**
- `benchmark/results/metrics/query_results.json`
- `benchmark/results/reports/llm_query_benchmark.md` (with versioning)

**Key metrics:**
- Format E: 34.81s avg response time (fastest)
- Format E: 87.5% success rate (best)
- Format E: 2,419 avg input tokens (most efficient)

**Run command:**
```bash
# Single query
python3 run_queries.py --query Q1_dependency --format E

# All queries, all formats
python3 run_queries.py --all
```

---

## Key Differences

| Aspect | Serialization Benchmark | LLM Query Benchmark |
|--------|------------------------|---------------------|
| **Measures** | Format efficiency | LLM comprehension |
| **Time metric** | Serialization (ms) | LLM response (seconds) |
| **Primary KPI** | Tokens/node | Success rate + response time |
| **Duration** | ~1 second | ~5-10 minutes |
| **Cost** | Free (local) | API costs (Claude) |
| **Report file** | `serialization_benchmark.md` | `llm_query_benchmark.md` |

---

## Which Benchmark to Use?

### Use Serialization Benchmark when:
- Optimizing format structure
- Comparing token efficiency
- Testing new serialization approaches
- No API costs needed

### Use LLM Query Benchmark when:
- Evaluating format comprehension
- Testing query performance
- Comparing LLM response quality
- Validating format effectiveness

---

## Report File Naming

To avoid confusion and prevent overwrites:

**Old naming (problematic):**
- `summary.md` - ambiguous, always overwritten

**New naming (clear):**
- `serialization_benchmark.md` - serialization metrics
- `serialization_benchmark_001.md` - versioned if file exists
- `llm_query_benchmark.md` - LLM query metrics
- `llm_query_benchmark_001.md` - versioned if file exists

---

## Example Workflow

```bash
# 1. Test serialization efficiency
python3 run_benchmark.py
# Output: serialization_benchmark.md (tokens/node, serialization time)

# 2. Test LLM comprehension
python3 run_queries.py --all
# Output: llm_query_benchmark.md (response time, success rate)

# 3. Compare results
cat benchmark/results/reports/serialization_benchmark.md
cat benchmark/results/reports/llm_query_benchmark.md
```

---

## Critical Distinction

**Serialization time (ms) ≠ LLM response time (seconds)**

- Serialization: 0.76ms to convert graph to Format E
- LLM query: 34.81s for Claude to analyze and respond

The LLM response time is **45,000× longer** than serialization time!

This is why optimizing format efficiency matters: the serialization overhead is negligible compared to LLM processing time, but token count directly impacts LLM performance.
