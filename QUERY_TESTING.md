# Query Testing Guide

How to run LLM comprehension tests using Claude CLI outside of this session.

## Prerequisites

### 1. Install Claude CLI

The query runner pipes prompts to the `claude` command. You need Claude CLI installed:

```bash
# Check if Claude CLI is available
which claude

# If not installed, you'll need to:
# - Install Claude Desktop/CLI from Anthropic
# - Ensure 'claude' command is in your PATH
```

**Alternative if Claude CLI not available:**
- Use this Claude Code session interactively (see Manual Testing below)
- Use Anthropic API with Python client (requires API key)

### 2. Activate Virtual Environment

```bash
cd /Users/andreas/Documents/Projekte/dev/aise/Graph
source venv/bin/activate
```

## Running Queries

### Quick Start

```bash
# Test single query with most efficient format
python3 run_queries.py --query Q1_dependency --format E
```

### Usage Examples

**1. Single Query, Single Format**
```bash
python3 run_queries.py --query Q1_dependency --format E
```
- Tests: "What does NavCalculateRoute depend on?"
- Format: E (GraphV3+ Compact, ~2,200 tokens)
- Output: Response + metrics

**2. Single Query, All Formats (Compare Comprehension)**
```bash
python3 run_queries.py --query Q1_dependency
```
- Tests same query across formats A-E
- Compares token usage and response quality
- Useful for format evaluation

**3. All Queries, Single Format**
```bash
python3 run_queries.py --format E
```
- Tests all 8 query types (Q1-Q8) with Format E
- Shows comprehensive LLM comprehension

**4. Full Test Suite (All Queries × All Formats)**
```bash
python3 run_queries.py --all
```
- Runs 40 tests (8 queries × 5 formats)
- Takes ~10-20 minutes depending on response time
- Generates complete comparison report

## Query Types

| Query ID | Type | Description | Expected Scope |
|----------|------|-------------|----------------|
| Q1_dependency | Dependency | What does NavCalculateRoute depend on? | 2 dependencies |
| Q2_impact | Impact | What breaks if I remove DashReceiveInput? | 5-10 impacts |
| Q3_flow_trace | Flow | Trace UrbanDriver → Passenger path | 4-5 nodes |
| Q4_module_reqs | Requirements | What requirements does NavigationModule satisfy? | 3-5 requirements |
| Q5_rename | Update | Rename NavCalculateRoute → ComputeOptimalRoute | Modified graph |
| Q6_create | Create | Add new function ValidateDestination | Modified graph |
| Q7_delete | Delete | Check if safe to remove EnergyReportStatus | Safety analysis |
| Q8_validation | Validation | Check entire graph for ontology violations | Compliance report |

## Format Comparison

| Format | Description | Tokens (G1) | Best For |
|--------|-------------|-------------|----------|
| **E** | Ultra-compact | 2,173 | Token efficiency |
| **D** | Markdown | 2,255 | Readability |
| **B** | Minimal JSON | 4,018 | JSON parsing |
| **C** | Hybrid JSON | 4,850 | Nesting optimization |
| **A** | Flat JSON | 6,981 | Baseline comparison |

## Output Files

Results are saved to:

```
benchmark/results/
├── metrics/query_results.json       # Raw metrics
└── reports/query_testing.md         # Human-readable report
```

**View report:**
```bash
cat benchmark/results/reports/query_testing.md
```

## Manual Testing (No Claude CLI Required)

If Claude CLI is not available, you can test manually:

### Step 1: Generate Prompt
```bash
python3 << 'EOF'
from benchmark.queries.query_runner import QueryRunner

runner = QueryRunner()
query_config = runner.queries['Q1_dependency']
graph_content = runner.load_serialized_graph('E', 'G1')
prompt = runner.build_prompt(graph_content, query_config['query'], 'E')

print(prompt)
EOF
```

### Step 2: Copy Output and Paste to Claude

Copy the generated prompt and paste it into:
- This Claude Code session
- Claude.ai web interface
- Claude Desktop app

### Step 3: Evaluate Response

Check if Claude correctly identifies:
- `AC:UrbanInfrastructure.002` (Traffic data)
- `FN:NavReceiveDestination.002` (Location data)

## Troubleshooting

### Error: 'claude' command not found

**Solution 1: Use manual testing** (see above)

**Solution 2: Install Claude CLI** (if available)
```bash
# Check Anthropic documentation for CLI installation
```

**Solution 3: Use Python API** (requires modification)
```python
# In query_runner.py, replace subprocess call with:
import anthropic
client = anthropic.Anthropic(api_key="your-key")
response = client.messages.create(
    model="claude-sonnet-4",
    messages=[{"role": "user", "content": prompt}]
)
```

### Error: Import errors

```bash
# Ensure venv is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Slow responses

- Claude responses can take 5-30 seconds depending on graph size
- Format E is fastest (smallest input)
- Format A is slowest (largest input)

## Expected Results

**Q1 Dependency Query (Format E):**
- Input tokens: ~2,244
- Output tokens: ~200-300
- Response time: 5-10 seconds
- Expected accuracy: 100% (2/2 dependencies found)

**Full Test Suite:**
- Total time: 10-20 minutes
- Success rate: Should be >90% across all formats
- Format E should have fastest response times

## Next Steps

After running queries:

1. **Review report**: `cat benchmark/results/reports/query_testing.md`
2. **Compare formats**: Which format has best comprehension score?
3. **Analyze failures**: Did any queries fail? Why?
4. **Update documentation**: Add findings to requirements.md

## Author

andreas@siglochconsulting
