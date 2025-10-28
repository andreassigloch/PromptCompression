# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository is dedicated to evaluating and optimizing graph serialization formats for LLM token efficiency. The focus is on systems engineering ontology graphs exported from Neo4j, comparing different representation formats to minimize token costs while maintaining readability and queryability.

**Primary Goal**: Identify the optimal format for representing graph data (nodes and relationships) to LLMs that balances:
- Token efficiency
- Human and LLM readability
- Query performance
- Collision-free identification

## Ontology Schema

The project works with a systems engineering ontology defined in [ontology_schema.json](ontology_schema.json) with the following core elements:

### Node Types (in hierarchical order)
1. **SYS** - System containers
2. **UC** - Use cases
3. **ACTOR** - External entities
4. **FCHAIN** - Function chains (sequences)
5. **FUNC** - Functions (specific capabilities)
6. **REQ** - Requirements
7. **TEST** - Verification/validation
8. **MOD** - Modules (physical allocation)
9. **SCHEMA** - Global data structure definitions

### Relationship Types
- **compose** - Composition (nesting relationship, e.g., SYS→UC, UC→FCHAIN, FCHAIN→FUNC)
- **flow** - Functional dependency (chains, e.g., ACTOR→FUNC→FUNC→ACTOR)
- **satisfy** - Specification (e.g., FUNC→REQ)
- **verify** - Testing (e.g., REQ→TEST)
- **allocate** - Physical allocation (e.g., MOD→FUNC)
- **relation** - Generic relationship (any-to-any)

### Critical Ontology Rules
- All names: PascalCase, max 25 characters
- No isolated elements (must have at least one link)
- Functions must have: at least one REQ, input/output (Actor or Function), exactly one MOD allocation
- Flow relationships form functional chains (ACTOR → FUNC → ... → ACTOR)
- Flow cycles must have exit paths
- Requirements must have at least one TEST
- Leaf use cases must have at least one ACTOR
- External data structures require SCHEMA node definitions

## ID Strategy: Semantic IDs

The repository uses a **Semantic ID format** for optimal token efficiency and readability:

**Format**: `{Name}.{Type}.{Counter}`

**Examples**:
- `ParseInput.FUNC.001` - First function named "ParseInput"
- `ParseInput.REQ.001` - First requirement named "ParseInput" (different type, no collision)
- `ProcessData.FUNC.002` - Second function named "ProcessData"
- `UserConfig.SCHEMA.001` - First schema named "UserConfig"

**Benefits**:
- ~5 tokens per ID (50% reduction vs UUID, only +3 tokens vs cryptic short IDs like "F:001")
- Self-documenting (type is embedded)
- Collision-proof (counter ensures uniqueness within name+type)
- Pattern-matchable (e.g., filter all `.FUNC.` or `ParseInput.*`)
- Natural sorting

**Implementation**:
- Neo4j UUIDs remain the canonical identifier
- Semantic IDs are generated for LLM context serialization
- Bidirectional mapping maintained for resolution

## Format Evaluation Framework

The repository is designed to test multiple serialization formats:

### Active Format Variants
1. **Format A: Flat JSON** - Baseline with full properties (~87-140 tokens/node)
2. **Format D: GraphV3+ Markdown** - Human-readable text format (~33-45 tokens/node)
3. **Format E: GraphV3+ Compact** - Ultra-efficient pipe-separated (~26-43 tokens/node) **← Production default**
4. **Format F: Python+Markdown Pseudo-Code** - Developer-friendly format (~32-49 tokens/node)

**Removed Formats:**
- **Format B**: Minimal JSON removed from test cycle (2025-10-20)
- **Format C**: Hybrid JSON removed after underperforming Format B by 20-33%

**Format Selection Guide:**
- **Format E**: Production queries (token efficiency priority, 8-22% cheaper than F)
- **Format F**: Development workflows (human readability priority, Python-like syntax)

### Test Matrix Dimensions
- **Graph sizes**: G0 (14 nodes for local models), G1 (50 nodes), G3 (200 nodes)
- **Models**: Claude (default), Local LLM via http://192.168.78.202:1234/v1/
- **Name collision rates**: 0%, 15% (tests counter effectiveness)
- **Query types**: Dependency queries, impact analysis, data flow tracing

**Note:** G2 (100 nodes) removed from test cycle to streamline testing (2025-10-20)

### Expected Token Costs (per node)
- Full UUID: ~25 tokens
- Short ID (F:001): ~12 tokens
- **Semantic ID: ~15 tokens** (optimal sweet spot)

## Development Workflow

### Test Architecture
```
1. Generate test graphs from Neo4j (various sizes)
2. Serialize to all formats with semantic IDs
3. Execute LLM queries via Claude Code
4. Aggregate token metrics and quality scores
5. Generate comparison report
```

### Graph Export from Neo4j
When exporting graphs:
- Generate semantic IDs using `{sanitized_name}.{type}.{counter}`
- Maintain UUID mapping for reference
- Include node properties: Name, Descr, Type
- Include relationship properties: type, FlowDescr, FlowDef (for flow relationships)

### Format Serialization
All formats should:
- Use semantic IDs consistently
- Group nodes by type for readability
- Include minimal but sufficient context (desc, file location if applicable)
- Optimize for LLM parsing patterns

### Example Format E (Compact - Production Default)
```
## Nodes
FN:ParseInput.001|FN:ValidateData.001
RQ:ParseInput.001

## Edges
FN:ParseInput.001 -fl-> FN:ValidateData.001 (parsed data)
FN:ParseInput.001 -sf-> RQ:ParseInput.001
```

**Format E Benefits:**
- ASCII-only operators (no Unicode encoding issues)
- 26-45 tokens/node (most efficient)
- Simple, consistent edge format: `-type->`
- Best LLM performance (100% success rate, fastest response time)

### Example Format F (Python+Markdown - Developer-Friendly)
```python
# === Graph Name ===

## Nodes

### Functions (FUNC)
ParseInput = "FN:ParseInput.001"  # Parse user input
ValidateData = "FN:ValidateData.001"  # Validate parsed data

### Requirements (REQ)
ParseReq = "RQ:ParseInput.001"  # Input parsing requirement

## Relationships

### Flow (flow)
ParseInput >> ValidateData: "parsed data"

### Satisfy (satisfy)
ParseInput -> ParseReq
```

**Format F Benefits:**
- Python-like syntax (high LLM training coverage, familiar to developers)
- Markdown structure (clear sections, IDE support)
- 32-49 tokens/node (only 8-22% more than Format E)
- Superior human readability
- 100% LLM comprehension (equal to Format E)

## Python Development

This project follows Python best practices:
- Always use virtual environment (see global CLAUDE.md rules)
- Neo4j driver for graph queries
- Pandas for metrics aggregation
- tiktoken for token counting

### Virtual Environment Setup
```bash
# Check if venv exists
ls -la | grep venv

# Activate venv (REQUIRED before running any Python scripts)
source venv/bin/activate

# Verify activation
which python  # Should show ./venv/bin/python
```

## Common Development Commands

### 1. Serialization Benchmark (Format Efficiency)
Measures how efficiently formats serialize graph data (tokens/node, serialization time).

```bash
# Run full serialization benchmark
source venv/bin/activate && python3 run_benchmark.py

# Output: benchmark/results/reports/serialization_benchmark.md
# Metrics: tokens/node, serialization time (ms), file size
```

### 2. LLM Query Benchmark (Comprehension Testing)
Tests how well LLMs understand and answer queries about graphs in different formats.

```bash
# Single query with specific format (default: Claude)
source venv/bin/activate && python3 run_queries.py --query Q1_dependency --format E

# Test with local LLM instead of Claude
source venv/bin/activate && python3 run_queries.py --query Q1_dependency --format E --model local

# All queries with one format
source venv/bin/activate && python3 run_queries.py --format E

# Single query across all formats
source venv/bin/activate && python3 run_queries.py --query Q1_dependency

# Full test suite (all queries × all formats × Claude)
source venv/bin/activate && python3 run_queries.py --all

# Full test suite with local LLM
source venv/bin/activate && python3 run_queries.py --all --model local

# Output: benchmark/results/reports/llm_query_benchmark.md
# Metrics: LLM response time (s), success rate, token counts, model used
```

**Model Options:**
- `--model claude` (default) - Uses Claude CLI (current default model)
- `--model haiku-4.5` - Uses Claude Haiku 4.5 (fast, cost-effective)
- `--model sonnet-4.5` - Uses Claude Sonnet 4.5 (balanced performance)
- `--model local` - Uses local LLM at http://192.168.78.202:1234/v1/ (OpenAI-compatible API)

**Available Formats:**
- A: Flat JSON (baseline, ~87-140 tokens/node)
- D: GraphV3+ Markdown (~33-45 tokens/node)
- E: GraphV3+ Compact (~26-43 tokens/node) **← Production default**
- F: Python+Markdown Pseudo-Code (~32-49 tokens/node) **← Developer-friendly**

**Available Queries:**
- Q1_dependency - Find dependencies of a function
- Q2_impact - Analyze downstream impacts
- Q3_flow_trace - Trace data flow chains
- Q4_module_requirements - List requirements by module
- Q5_rename / Q5_rename_optimized - Rename function (diff-based)
- Q6_create / Q6_create_optimized - Add new function (diff-based)
- Q7_delete / Q7a_safety_check - Safety analysis for deletion
- Q8_validation - Validate graph against ontology rules

**Note:** Use `_optimized` variants for modification queries (Q5, Q6, Q7) - they request diffs instead of complete graphs, eliminating timeouts.

### 3. LLM Model Comparison Benchmark
Comprehensive comparison of Haiku 4.5, Sonnet 4.5, and Local LLM across all queries and formats.

```bash
# Full benchmark (all models, all formats, all queries)
source venv/bin/activate && python3 run_llm_benchmark.py

# Test only Format E (most efficient)
source venv/bin/activate && python3 run_llm_benchmark.py --formats E

# Test specific models
source venv/bin/activate && python3 run_llm_benchmark.py --models haiku-4.5 sonnet-4.5

# Test specific query across all models
source venv/bin/activate && python3 run_llm_benchmark.py --query Q1_dependency

# Output:
# - benchmark/results/metrics/llm_benchmark_consolidated_TIMESTAMP.json
# - benchmark/results/reports/llm_benchmark_comparison_TIMESTAMP.md
# - Intermediate results per model: llm_benchmark_MODEL_TIMESTAMP.json
```

**Use Cases:**
- Compare cost vs performance (Haiku 4.5 vs Sonnet 4.5)
- Validate local LLM quality against Claude models
- Optimize format selection per model type
- Generate model performance reports

### 4. Scheduled Benchmark (24-Hour Testing)
Runs LLM query benchmarks every 2 hours for 24 hours.

```bash
# Start in background
nohup python3 run_scheduled_benchmark.py > benchmark_log.txt 2>&1 &

# Monitor progress
tail -f benchmark_log.txt

# Check if running
ps aux | grep run_scheduled_benchmark
```

### 5. Benchmark Iterations (Multiple Runs)
Runs serialization benchmarks multiple times for consistency testing.

```bash
source venv/bin/activate && python3 run_benchmark_iterations.py
```

## Benchmark Types (Critical Distinction)

**Three separate benchmarks measure different aspects:**

| Aspect | Serialization Benchmark | LLM Query Benchmark | LLM Model Comparison |
|--------|------------------------|---------------------|----------------------|
| Script | `run_benchmark.py` | `run_queries.py` | `run_llm_benchmark.py` |
| Measures | Format efficiency | LLM comprehension (single model) | Cross-model performance |
| Time metric | Serialization (ms) | LLM response (seconds) | LLM response (seconds) |
| Primary KPI | Tokens/node | Success rate + response time | Model accuracy + cost efficiency |
| Duration | ~1 second | ~5-10 minutes | ~15-30 minutes (3 models) |
| Cost | Free (local) | API costs (single model) | API costs (multiple models) |
| Report file | `serialization_benchmark.md` | `llm_query_benchmark.md` | `llm_benchmark_comparison.md` |
| Models tested | N/A | 1 (specified) | 3 (Haiku 4.5, Sonnet 4.5, Local) |

**Key insights:**
- LLM response time (34.81s) is 45,000× longer than serialization time (0.76ms)
- Format optimization impacts LLM performance, not serialization speed
- Model comparison reveals cost vs quality tradeoffs across Haiku, Sonnet, and local models

## Query Optimization Pattern (Diff-Based Modifications)

For graph modification queries (rename, create, delete), use the **diff-based pattern** to avoid timeouts:

**Problem:** Original queries requested complete graph regeneration (7,000+ tokens), causing 120s+ timeouts.

**Solution:** Request ONLY changes (diffs), reducing output to 400-600 tokens.

**Template:**
```
Given this graph, [perform modification].

IMPORTANT: Do NOT return the complete graph. Return ONLY the changes:

## Changes Required
[Structured template for specific change type]

## Summary
- Nodes added/modified/removed: [count]
- Edges added/modified/removed: [count]
```

**Results:**
- Success rate: 41.7% → 100%
- Response time: 120s+ timeout → 15-27s (87% faster)
- Output tokens: 7,000+ → 400-600 (93% reduction)

See [QUERY_OPTIMIZATION_RESULTS.md](QUERY_OPTIMIZATION_RESULTS.md) for detailed analysis.

## Key Design Principles

1. **Schema-driven**: Use [ontology_schema.json](ontology_schema.json) as single source of truth
2. **Token efficiency**: Every format optimization is measured in tokens/node
3. **Readability matters**: Balance compactness with LLM/human comprehension
4. **Real-world testing**: Use actual Neo4j data, not mock data
5. **Systematic comparison**: Test multiple formats, sizes, and query types
6. **Diff-based modifications**: Request changes only, not complete graphs

## Code Architecture

### Core Components

**benchmark/core/**
- `benchmark_runner.py` - Serialization benchmark orchestration
- `token_counter.py` - tiktoken-based token counting for Claude models
- `semantic_id.py` - Semantic ID generation ({Name}.{Type}.{Counter})

**benchmark/formats/**
- `base_serializer.py` - Abstract base class for all serializers
- `format_a_flat_json.py` - Full JSON (87-140 tokens/node)
- `format_b_minimal_json.py` - Abbreviated JSON (45-80 tokens/node)
- `format_d_graphv3_markdown.py` - Markdown format (33-45 tokens/node)
- `format_e_graphv3_compact.py` - Ultra-compact (26-43 tokens/node) **RECOMMENDED**

**benchmark/queries/**
- `query_runner.py` - LLM query execution via Claude CLI
- `concrete_queries.json` - Query definitions with optimized variants

**benchmark/generators/**
- `graph_extender.py` - Generates test graphs with name collision scenarios

### Entry Points

**Top-level scripts:**
- `run_benchmark.py` - Serialization benchmark (format efficiency)
- `run_queries.py` - LLM query benchmark (comprehension testing)
- `run_scheduled_benchmark.py` - 24-hour scheduled testing
- `run_benchmark_iterations.py` - Multiple serialization runs

### Data Flow

```
1. Load test graphs (G1/G2/G3) from benchmark/test_data/
2. Serialize to all formats using benchmark/formats/*_serializer.py
3. Save to benchmark/results/serialized/format_*_*.txt
4. Execute queries via query_runner.py (pipes to Claude CLI)
5. Aggregate metrics and generate reports
6. Save to benchmark/results/reports/
```

## Documentation Files

**Core Documentation:**
- [CLAUDE.md](CLAUDE.md) - This file (project guidance)
- [ontology_schema.json](ontology_schema.json) - Complete ontology definition (canonical reference)
- [uid.md](uid.md) - Detailed analysis of ID strategies and token costs
- [formateval.md](formateval.md) - Format evaluation test architecture

**Benchmark Analysis:**
- [BENCHMARK_TYPES.md](BENCHMARK_TYPES.md) - Explains serialization vs LLM benchmarks
- [QUERY_OPTIMIZATION_RESULTS.md](QUERY_OPTIMIZATION_RESULTS.md) - Diff-based optimization analysis
- [LLM_ANSWER_CONSISTENCY_ANALYSIS.md](LLM_ANSWER_CONSISTENCY_ANALYSIS.md) - Cross-run consistency study
- [SCHEDULED_TESTING.md](SCHEDULED_TESTING.md) - 24-hour testing workflow

**Research:**
- [STRUCTURED_OUTPUT_RESEARCH.md](STRUCTURED_OUTPUT_RESEARCH.md) - Format E as structured output format

## Important Constraints

- Names are PascalCase, max 25 chars (per ontology rules)
- All functions must satisfy ontology connectivity rules
- Flow relationships must form valid chains (Actor input → Functions → Actor output)
- External data structures must be defined via SCHEMA nodes
- Always activate venv before running Python scripts
- Use optimized query variants (_optimized suffix) for modification operations
