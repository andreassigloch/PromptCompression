# Query Testing Framework

Tests LLM comprehension across different serialization formats using concrete queries against real graph nodes.

## Query Design

All queries reference **actual nodes** from the test graphs:

- **Q1 (Dependency)**: What does `NavCalculateRoute` depend on?
- **Q2 (Impact)**: What breaks if I remove `DashReceiveInput`?
- **Q3 (Flow Trace)**: Path from `UrbanDriver` to `Passenger` through navigation
- **Q4 (Requirements)**: What requirements does `NavigationModule` satisfy?
- **Q5 (Rename)**: Rename `NavCalculateRoute` to `ComputeOptimalRoute`
- **Q6 (Create)**: Add new function `ValidateDestination`
- **Q7 (Delete)**: Safely remove `EnergyReportStatus`
- **Q8 (Validation)**: Check entire graph for ontology rule violations

## Manual Testing (Current Approach)

Since automated Claude piping requires API setup, you can test manually:

### Step 1: Pick a Query + Format

```bash
# View query details
cat benchmark/queries/concrete_queries.json | jq '.queries.Q1_dependency'

# View serialized graph (Format E, Graph G1)
cat benchmark/results/serialized/format_E_G1.txt
```

### Step 2: Combine Graph + Query

```bash
# Create test prompt
cat > /tmp/test_query.txt <<'EOF'
I have a systems engineering graph in GraphV3+ Compact format.

# Graph Data

[PASTE CONTENT FROM format_E_G1.txt HERE]

# Query

Given this graph, what does NavCalculateRoute depend on? List all direct dependencies (inputs, data sources, or functions it calls).

# Instructions

Please analyze the graph and answer the query. Be specific and reference actual node IDs from the graph.
EOF
```

### Step 3: Test with Claude

**Option A: Pipe to Claude Code CLI (if available)**
```bash
cat /tmp/test_query.txt | claude
```

**Option B: Copy-paste to Claude Code UI**
1. Open Claude Code
2. Paste the combined prompt
3. Observe response quality and token usage

**Option C: Use this project's Claude instance (you're here!)**
```
Just paste the combined prompt as a message to me!
```

## Example Test Case

### Query Q1 with Format E (Compact)

**Graph Snippet**:
```
FN:NavReceiveDestination.002|FN:NavCalculateRoute.002|FN:NavProvideDirections.002

## Flows
AC:UrbanDriver.002 → FN:NavReceiveDestination.002 (Destination input)
AC:UrbanInfrastructure.002 → FN:NavCalculateRoute.002 (Traffic data)
FN:NavReceiveDestination.002 → FN:NavCalculateRoute.002 (Location data)
FN:NavCalculateRoute.002 → FN:NavProvideDirections.002 (Route plan)
```

**Query**: "What does NavCalculateRoute depend on?"

**Expected Answer**:
- `NavReceiveDestination` (provides location data via flow)
- `UrbanInfrastructure` (provides traffic data via flow)

**Evaluation Criteria**:
- ✓ Identified both dependencies
- ✓ Referenced correct semantic IDs
- ✓ Explained relationship types (flow)

## Automated Testing (Future)

The `query_runner.py` script provides a framework for automation:

```python
from benchmark.queries.query_runner import QueryRunner

runner = QueryRunner()

# Run single query
result = runner.run_query("Q1_dependency", "E")

# Run all queries across all formats
results = runner.run_all_queries(formats=['D', 'E'])

# Save results
runner.save_results()
runner.save_query_report()
```

**To enable automation**, implement Claude API piping in `query_runner.py`:

```python
def execute_query_with_claude(self, prompt: str, timeout: int = 30):
    # Replace placeholder with actual Claude API call
    process = subprocess.Popen(
        ['claude'],  # Or API endpoint
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    response, _ = process.communicate(input=prompt.encode(), timeout=timeout)
    return response.decode(), time_taken, True
```

## Token Efficiency Impact on Queries

| Format | G1 Input Tokens | Notes |
|--------|----------------|-------|
| A (Flat JSON) | ~7,000 | Verbose, but structured |
| B (Minimal JSON) | ~4,000 | Good balance |
| C (Hybrid) | ~4,850 | Nesting helps |
| D (Markdown) | ~2,255 | Very readable |
| E (Compact) | ~2,173 | **Most efficient** |

**Implication**: Format E allows testing with **3x larger graphs** in same context window compared to Format A.

## Current Status

- ✅ **Concrete queries defined** with real node references
- ✅ **Query templates ready** for all 8 query types
- ✅ **Query runner framework** implemented
- ⏳ **Automated execution** pending Claude API integration
- 📝 **Manual testing** fully supported (see steps above)

## Next Steps

1. **Manual validation**: Test each query type with Formats D & E
2. **Collect qualitative results**: Note comprehension quality differences
3. **Implement automation**: Add Claude API piping when available
4. **Scoring rubric**: Define accuracy metrics for automated evaluation
