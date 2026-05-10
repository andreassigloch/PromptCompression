# Prompt Compression for Graphs Data

How we achieved > 60% prompt length reduction for Handling Graph Data with LLM´s.

## The Challenge: Making Graph Data Work with LLMs

When building LLM-powered systems engineering tools, we face a fundamental constraint: token limits. A typical systems architecture graph with 200 nodes (Thats the context for the task, not the whole graph) can consume thousands of tokens when serialized to JSON—leaving little room for actual queries and responses. For production systems querying graphs repeatedly, this translates to significant API costs and slower response times.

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

## The solution approach
A) for each node we had a UUID(4) on Input and Output. In an interim solution I already used 4 digit temporary ID giving a good reduction
B) Reducing verbose field names, type names, structure 
C) Creating efficient coding for the frequnent used 1:n edges like a->b; a->c vs. a->b,c
D) The result shall be perfect readable by LLM, decipherable for software engineers

## The Formats

We defined Format A to F, from verbose JSON (A) in several iterations down to our favourite format (E)

### Format A: Flat JSON (Baseline)
Traditional graph JSON with full node properties:

```json
{
  "nodes": [
    {
      "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
      "name": "NavCalculateRoute",
      "type": "FUNC",
      "description": "Determine optimal route based on traffic",
      "properties": {...}
    }
  ],
  "edges": [
    {
      "from": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
      "to": "c9e6679-7425-40de-944b-e07fc1f90ae7",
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


## The Results

### Token Efficiency

| Format | Tokens/Node | 200-Node Graph | Reduction vs JSON |
|--------|-------------|----------------|-------------------|
| **A: Flat JSON** | 87-140 | 2,800 tokens | Baseline |
| **E: Compact** | 26-43 | **900 tokens** | **69%** |


**Key finding:** Format E fits **3× more content** in the same context window.

### LLM Comprehension (Claude Sonnet 4.5)

| Format | Success Rate | Avg Response Time | Status |
|--------|--------------|-------------------|--------|
| **A: Flat JSON** | 79% | 35.2s | Baseline |
| **E: Compact** | **100%** | **19.1s** | **Recommended** |


**Key Finding:** Its Faster. And a local 13b Model was able to digest the 200 Nodes with format(E)  


## Why Compact Formats Outperform
Analyzed by Claude:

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

I love the semantic id´s, even when still using "real" UUID(4) for managing versions of the nodes. And obviously the LLM too. Might help for Indexing and search according to some sources, but this wasnt part of the excercise.
The serialization and format checking effort is neglectable compared to the LLM demands, additional benefits for less data volume. 

This is NOT the most optimized format, of course you can further reduce "FUNC" to "F" "-" + ">" to "->" character, using single digit counters with hex or all printable characters. 

## The Broader Lesson

This research demonstrates a counterintuitive principle: **LLMs prefer structure over verbosity**. Just as compilers parse concise programming languages more efficiently than verbose XML, LLMs comprehend compact, pattern-rich formats better than explicit JSON.

The implications extend beyond graph serialization. Any domain feeding structured data to LLMs—database queries, API specifications, configuration files—can benefit from format optimization. The key is balancing compactness with readability, ensuring both LLMs and developers can work effectively.

The best format isn't always the most explicit one. For LLM-powered systems, compact representations with strong patterns and semantic naming outperform traditional verbose formats in both cost and quality.

---

*This research was conducted using systems engineering ontology graphs (50-200 nodes) with Claude Haiku 4.5, Sonnet 4.5, and local LLMs. All code and benchmarks are open-source.*

**Author:** andreas@siglochconsulting
**Year:** 2025
**License:** MIT
