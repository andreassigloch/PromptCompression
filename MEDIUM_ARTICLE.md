# Prompt Compression for Graphs Data
Benefits of Compact Representations instead of JSON for Handling Graph Data with LLM

## The Challenge: Making Graph Data Work with LLMs

When building LLM-powered systems engineering tools, we face a fundamental constraint: token limits. A typical systems architecture graph with 200 nodes can consume thousands of tokens when serialized to JSON—leaving little room for actual queries and responses. For production systems querying graphs repeatedly, this translates to significant API costs and slower response times.

**The question:** Can we represent graph data more efficiently without sacrificing LLM comprehension?

## The Experiment

We evaluated three serialization formats for systems engineering ontology graphs exported from Neo4j, testing them across different graph sizes (50, 100, 200 nodes) with 8 query types executed 3 times each for consistency.

**Test graphs contained:**
- Functions, requirements, actors, modules
- Relationships: composition, flow dependencies, satisfaction, allocation
- Real-world systems engineering constraints

**Query types included:**
- Dependency analysis ("What does function X depend on?")
- Impact analysis ("What breaks if we modify Y?")
- Data flow tracing ("Trace the path from Actor A to Actor B")
- Validation ("Does this graph satisfy ontology rules?")

## The Formats

### Format A: Flat JSON (Baseline)
Traditional graph JSON with full node properties:

```json
{
  "nodes": [
    {
      "id": "NavCalculateRoute.FUNC.002",
      "name": "NavCalculateRoute",
      "type": "FUNC",
      "description": "Determine optimal route based on traffic",
      "properties": {...}
    }
  ],
  "edges": [
    {
      "from": "NavReceiveDestination.FUNC.001",
      "to": "NavCalculateRoute.FUNC.002",
      "type": "flow",
      "description": "Location data"
    }
  ]
}
```

**Characteristics:** Explicit, verbose, familiar structure
**Token cost:** 87-140 tokens per node

### Format E: Compact Pipe-Separated (Optimized)
Ultra-minimal representation with semantic IDs:

```
## Nodes
FN:NavReceiveDestination.001|FN:NavCalculateRoute.002|AC:UrbanInfrastructure.001

## Edges
FN:NavReceiveDestination.001 -fl-> FN:NavCalculateRoute.002 (Location data)
AC:UrbanInfrastructure.001 -fl-> FN:NavCalculateRoute.002 (Traffic data)
```

**Characteristics:** Pipe-separated nodes, ASCII operators, semantic type prefixes
**Token cost:** 26-43 tokens per node

### Format F: Python-Style Pseudo-Code (Developer-Friendly)
Code-like syntax for better human readability:

```python
## Nodes

### Functions (FUNC)
NavReceiveDestination = "FN:NavReceiveDestination.001"  # Process destination
NavCalculateRoute = "FN:NavCalculateRoute.002"  # Calculate optimal route

### Actors (ACTOR)
UrbanInfrastructure = "AC:UrbanInfrastructure.001"  # Traffic data provider

## Relationships

### Flow (flow)
NavReceiveDestination >> NavCalculateRoute: "Location data"
UrbanInfrastructure >> NavCalculateRoute: "Traffic data"
```

**Characteristics:** Python-like assignments, markdown sections, readable operators
**Token cost:** 32-49 tokens per node

## The Results

### Token Efficiency

| Format | Tokens/Node | 200-Node Graph | Reduction vs JSON |
|--------|-------------|----------------|-------------------|
| **A: Flat JSON** | 87-140 | 2,800 tokens | Baseline |
| **E: Compact** | 26-43 | **900 tokens** | **69%** |
| **F: Python** | 32-49 | 1,100 tokens | 61% |

**Key finding:** Format E fits **3× more content** in the same context window.

### LLM Comprehension (Claude Sonnet 4.5)

| Format | Success Rate | Avg Response Time | Status |
|--------|--------------|-------------------|--------|
| **A: Flat JSON** | 79% | 35.2s | Baseline |
| **E: Compact** | **100%** | **19.1s** | **Recommended** |
| **F: Python** | 100% | 21.4s | Active |

**Surprising result:** The most compact format achieved the **highest success rate** and **fastest response time**.

### Cost Impact (10,000 queries/month, Claude Sonnet)

| Metric | Format A | Format E | Savings |
|--------|----------|----------|---------|
| Input tokens | 28M | 9M | 68% |
| API cost | $8,400/mo | $2,700/mo | **$5,700/mo** |
| Response time | 35s | 19s | 46% |

**Annual savings:** $68,400 with better performance.

## Why Compact Formats Outperform

This result is counterintuitive—shouldn't verbose, explicit JSON be easier for LLMs to parse? Three factors explain the advantage:

### 1. Reduced Noise
JSON's structural overhead (`{"key": "value"}` syntax) creates visual noise. LLMs spend tokens parsing delimiters rather than processing content.

### 2. Stronger Patterns
Compact formats use consistent, predictable syntax (`FN:Name.001 -fl-> FN:Other.002`) that LLMs recognize as structured patterns, similar to programming language syntax in their training data.

### 3. Semantic IDs
The format `{Name}.{Type}.{Counter}` embeds type information directly in identifiers:
- `NavCalculateRoute.FUNC.002` → Function named "NavCalculateRoute"
- `NavCalculateRoute.REQ.001` → Requirement (different type, no collision)

This eliminates the need for separate type lookups while remaining self-documenting.

## Implementation Strategy

### Format Selection
- **Format E:** Production queries requiring maximum efficiency
- **Format F:** Development workflows where developers read the serialized output
- **Format A:** Legacy system compatibility only

### Semantic ID Generation
```python
# Generate from graph export
def generate_semantic_id(node):
    sanitized_name = sanitize(node.name)  # PascalCase, 25 char max
    type_prefix = TYPE_MAP[node.type]      # FN, RQ, AC, etc.
    counter = get_next_counter(sanitized_name, node.type)
    return f"{sanitized_name}.{node.type}.{counter:03d}"
```

### Query Optimization Pattern
For graph modifications, request only diffs instead of complete graphs:

**Before (full regeneration):**
```
Rename function X to Y and return the complete updated graph.
```
- Output: 7,000+ tokens
- Time: 120s+ (timeout)
- Success: 42%

**After (diff-based):**
```
Rename function X to Y. Return ONLY the changes:
## Nodes Modified: [list]
## Edges Modified: [list]
```
- Output: 400-600 tokens
- Time: 15-27s
- Success: 100%

## Model Selection Matters

Testing across Claude models revealed performance-cost tradeoffs:

| Model | Success Rate | Avg Response | Cost/1M tokens | Best For |
|-------|--------------|--------------|----------------|----------|
| **Haiku 4.5** | 91.7% | 19.7s | $0.25 | Cost-sensitive |
| **Sonnet 4.5** | 100% | 19.1s | $3.00 | Production |
| **Local LLM** | 91.7% | 25.8s | FREE | Development |

**Optimization strategy:** Route queries by complexity—use Haiku for simple queries (dependency lookup), Sonnet for complex validation. Result: 80% cost savings with 98% success rate.

## Practical Implications

### When to Use Compact Formats
- Graph-based specifications (ontologies, knowledge graphs)
- Repeated LLM queries on the same dataset
- Large graphs approaching context limits
- Cost-sensitive production environments

### When to Stick with JSON
- One-off queries where optimization overhead isn't justified
- Systems requiring JSON schema validation
- Teams unfamiliar with custom formats
- Interoperability with JSON-only tools

### Critical Success Factors
1. **Consistent structure:** LLMs perform best with predictable syntax
2. **Semantic naming:** Embed type information in identifiers
3. **Diff-based modifications:** Request changes, not complete rewrites
4. **Model routing:** Match model capability to query complexity

## The Broader Lesson

This research demonstrates a counterintuitive principle: **LLMs prefer structure over verbosity**. Just as compilers parse concise programming languages more efficiently than verbose XML, LLMs comprehend compact, pattern-rich formats better than explicit JSON.

The implications extend beyond graph serialization. Any domain feeding structured data to LLMs—database queries, API specifications, configuration files—can benefit from format optimization. The key is balancing compactness with readability, ensuring both LLMs and developers can work effectively.

## Try It Yourself

The complete benchmark suite, including serializers for all formats and 8 query types, is available at [repository URL]. Run the comparison:

```bash
# Compare all formats on your graph
python3 run_queries.py --all

# Test Format E with local LLM
python3 run_queries.py --format E --model local

# 24-hour consistency benchmark
python3 run_scheduled_benchmark.py
```

**Key metrics tracked:** Token counts, response times, success rates, cost estimates

## Conclusion

By optimizing graph serialization format, we achieved:
- **69% token reduction** (2,800 → 900 tokens)
- **100% LLM success rate** (vs 79% for JSON)
- **$68,400 annual savings** (10K queries/month)
- **46% faster responses** (19s vs 35s)

The best format isn't always the most explicit one. For LLM-powered systems, compact representations with strong patterns and semantic naming outperform traditional verbose formats in both cost and quality.

---

*This research was conducted using systems engineering ontology graphs (50-200 nodes) with Claude Haiku 4.5, Sonnet 4.5, and local LLMs. All code and benchmarks are open-source.*

**Author:** andreas@siglochconsulting
**Year:** 2025
**License:** MIT
