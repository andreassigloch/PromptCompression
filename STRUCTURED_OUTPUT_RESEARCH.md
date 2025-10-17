# Structured Output Research: Format E Compatibility

**Author:** andreas@siglochconsulting
**Date:** 2025-01-17
**Purpose:** Research whether Format E can be used as a "structured output" format for Claude and other LLMs

## Executive Summary

**Can Format E be used as structured output?** **Yes, but with limitations.**

- ✅ Claude supports custom text formats (not just JSON) via prompt engineering
- ✅ Format E is simpler and more token-efficient than JSON
- ❌ No native schema enforcement (like OpenAI's strict JSON mode)
- ✅ Can achieve consistency through prompt prefilling and examples
- ⚠️ Trade-off: Structured output constraints can impact reasoning abilities

**Recommendation:** Use Format E for **input context** (proven 87.5% success rate), use **JSON structured outputs for LLM responses** when schema validation is critical.

---

## Current State of LLM Structured Outputs (2025)

### OpenAI (GPT-4)
**Capability:** ✅ **Native structured output with schema enforcement**

- **Feature:** Structured Outputs with JSON Schema
- **Models:** GPT-4o, GPT-4o-mini (2024-08-06+)
- **Enforcement:** 100% schema adherence when `strict: true`
- **Performance:** 100% accuracy on complex JSON schemas (vs 40% for GPT-4 without)
- **Limitations:** JSON only, no custom text formats

**Implementation:**
```python
response = client.chat.completions.create(
    model="gpt-4o-2024-08-06",
    messages=[...],
    response_format={
        "type": "json_schema",
        "json_schema": {
            "name": "graph_output",
            "strict": true,
            "schema": {...}
        }
    }
)
```

### Anthropic (Claude)
**Capability:** ⚠️ **Soft enforcement via prompt engineering**

- **Feature:** No native constrained generation
- **Models:** Claude 3.7 Sonnet, Claude 3.5 Sonnet
- **Enforcement:** Prompt-based, ~95% consistency with good prompting
- **Flexibility:** Supports JSON, XML, and **custom text formats**
- **Approaches:**
  1. **Tool/Function calling** (most reliable for JSON)
  2. **Prompt prefilling** (for any format including Format E)
  3. **Extended thinking mode** (Sonnet 3.7)

**Implementation for Custom Format:**
```python
response = client.messages.create(
    model="claude-3-7-sonnet-20250219",
    messages=[
        {"role": "user", "content": "Generate graph..."},
        {"role": "assistant", "content": "## Nodes\n"}  # Prefill
    ],
    ...
)
```

### Other LLMs
- **Meta Llama 3.3, Qwen 2.5, Phi4:** Support XML with good reliability
- **vLLM, LlamaIndex:** Support grammar-based structured outputs (CFG)
- **LangChain:** Framework supports JSON, XML, and custom parsers

---

## Format E as Structured Output: Analysis

### Current Format E Specification

```
## Nodes
FN:ParseInput.001|FN:ValidateData.001
RQ:ParseReq.001

## Edges
FN:ParseInput.001 -fl-> FN:ValidateData.001 (parsed data)
FN:ParseInput.001 -sf-> RQ:ParseReq.001
```

### Compatibility Assessment

| Aspect | Assessment | Details |
|--------|-----------|---------|
| **Token Efficiency** | ✅ Excellent | 26-45 tokens/node (50-70% better than JSON) |
| **Human Readability** | ✅ High | ASCII-only, clear structure |
| **LLM Parseability** | ✅ Proven | 87.5% success rate in benchmarks |
| **Schema Enforcement** | ❌ None | Relies on LLM following instructions |
| **Validation** | ⚠️ Custom required | Need regex/parser for validation |
| **Native Support** | ❌ No | Not supported by any API natively |
| **Claude Compatibility** | ✅ High | Works well with prompt prefilling |
| **GPT-4 Compatibility** | ⚠️ Possible | But loses strict mode benefits |

---

## Use Case Recommendations

### ✅ Use Format E As Input Context (Proven)

**Current Usage:** Serializing graphs for LLM queries

**Benefits:**
- 87.5% query success rate (best in benchmarks)
- 34.81s average response time (fastest)
- 26-45 tokens/node (most efficient)
- Proven performance with Claude 3.5

**Example:**
```
User: Given this graph in Format E, what does NavCalculateRoute depend on?

## Nodes
[Format E serialized graph]

Claude: [Analyzes and responds based on graph]
```

### ⚠️ Use Format E For LLM Output (With Caveats)

**Use Case:** LLM generates new graph structures

**Approach:**
```python
# 1. Provide Format E specification in system prompt
system_prompt = """
When outputting graphs, use this format:

## Nodes
TYPE:Name.Counter|TYPE:Name.Counter

## Edges
TYPE:Name.Counter -rel-> TYPE:Name.Counter (optional description)
"""

# 2. Prefill assistant response
messages = [
    {"role": "user", "content": "Create a graph for user authentication"},
    {"role": "assistant", "content": "## Nodes\n"}  # Force Format E start
]
```

**Validation Required:**
```python
def validate_format_e(output: str) -> bool:
    """Validate Format E structure"""
    # Check for required sections
    if not re.search(r'^## Nodes\n', output, re.MULTILINE):
        return False
    if not re.search(r'^## Edges\n', output, re.MULTILINE):
        return False

    # Validate node syntax: TYPE:Name.Counter
    node_pattern = r'[A-Z]{2,3}:[A-Za-z]+\.\d{3}'

    # Validate edge syntax: A -type-> B
    edge_pattern = r'[A-Z]{2,3}:[A-Za-z]+\.\d{3} -[a-z]{2}-> [A-Z]{2,3}:[A-Za-z]+\.\d{3}'

    # Return validation result
    ...
```

**Risks:**
- No guaranteed schema adherence
- May need retry logic for malformed outputs
- More complex validation than JSON

### ❌ Don't Use Format E When You Need Guarantees

**Use JSON structured outputs instead when:**
- Schema validation is critical
- Processing untrusted LLM output
- Integrating with type-safe systems (TypeScript, Pydantic)
- Need 100% format compliance
- Using OpenAI with strict mode available

---

## Token Efficiency Comparison

### Graph Output Example (20 nodes, 30 edges)

| Format | Token Count | Relative Cost |
|--------|-------------|---------------|
| **Format E (Compact)** | ~900 tokens | 1.0× (baseline) |
| **Minimal JSON** | ~1,600 tokens | 1.8× |
| **Standard JSON** | ~2,800 tokens | 3.1× |
| **JSON with OpenAI strict** | ~2,800 tokens | 3.1× |

**Cost Calculation (GPT-4o pricing):**
- Format E: 900 tokens × $0.000003 = **$0.0027 per output**
- JSON strict: 2,800 tokens × $0.000003 = **$0.0084 per output**
- **Savings: 69%** ($0.0057 per query)

At 10,000 queries/month: **$57/month savings** with Format E

---

## Alternative Formats for Structured Outputs

### 1. TSV (Tab-Separated Values)

**Token Efficiency:** Best for tabular data (2× better than JSON)

```tsv
node_id	node_type	description
FN:Parse.001	FUNC	Parses input
RQ:Parse.001	REQ	Must parse input
```

**Pros:** Most token-efficient, simple
**Cons:** No nesting, poor for graphs

### 2. XML with Schema

**Token Efficiency:** Similar to JSON

```xml
<graph>
  <nodes>
    <node id="FN:Parse.001" type="FUNC">Parses input</node>
  </nodes>
  <edges>
    <edge from="FN:Parse.001" to="RQ:Parse.001" type="satisfy"/>
  </edges>
</graph>
```

**Pros:** Schema validation possible, widely supported
**Cons:** Verbose, more tokens than Format E

### 3. Columnar JSON

**Token Efficiency:** Better than row-based JSON

```json
{
  "ids": ["FN:Parse.001", "RQ:Parse.001"],
  "types": ["FUNC", "REQ"],
  "edges": [["FN:Parse.001", "RQ:Parse.001", "satisfy"]]
}
```

**Pros:** More compact, schema validation
**Cons:** Less readable, still more tokens than Format E

---

## Hybrid Approach: Best of Both Worlds

### Recommended Architecture

```
┌─────────────────────────────────────────────────────┐
│                   LLM Workflow                      │
└─────────────────────────────────────────────────────┘

INPUT CONTEXT (Format E):
  • Most token-efficient
  • Proven 87.5% success rate
  • Human-readable

        ↓

    LLM PROCESSING
    (Claude/GPT-4)

        ↓

OUTPUT (JSON Structured):
  • Schema validation
  • Type-safe parsing
  • 100% compliance (OpenAI strict mode)
```

### Implementation Example

```python
# 1. Input: Graph in Format E (efficient context)
context = format_e_serializer.serialize(graph)

# 2. Query with structured JSON output
response = client.chat.completions.create(
    model="gpt-4o-2024-08-06",
    messages=[
        {
            "role": "system",
            "content": "You analyze graphs. Input is Format E. Output must be JSON."
        },
        {
            "role": "user",
            "content": f"{context}\n\nWhat depends on NavCalculateRoute?"
        }
    ],
    response_format={
        "type": "json_schema",
        "json_schema": {
            "name": "dependency_analysis",
            "strict": true,
            "schema": {
                "type": "object",
                "properties": {
                    "dependencies": {
                        "type": "array",
                        "items": {"type": "string"}
                    },
                    "explanation": {"type": "string"}
                },
                "required": ["dependencies", "explanation"]
            }
        }
    }
)

# 3. Get validated JSON output
result = json.loads(response.choices[0].message.content)
# Guaranteed to have: result["dependencies"] and result["explanation"]
```

**Benefits:**
- ✅ Input uses 69% fewer tokens (Format E)
- ✅ Output is validated and type-safe (JSON)
- ✅ Best of both worlds

---

## Grammar-Based Structured Outputs

### vLLM / LlamaIndex Approach

For self-hosted models, grammar-based constrained generation is possible:

```python
from vllm import LLM, SamplingParams

# Define Format E grammar (simplified)
format_e_grammar = r"""
graph ::= nodes edges
nodes ::= "## Nodes\n" node_list
node_list ::= node ("\n" node)*
node ::= type ":" name "." counter
edges ::= "## Edges\n" edge_list
edge_list ::= edge ("\n" edge)*
edge ::= node " -" rel_type "-> " node (" (" description ")")?
"""

# Generate with grammar enforcement
llm = LLM(model="meta-llama/Llama-3.3-70B")
sampling_params = SamplingParams(
    guided_decoding_backend="outlines",
    grammar=format_e_grammar
)

output = llm.generate(prompt, sampling_params)
```

**Pros:**
- True format enforcement
- Works with any text format (not just JSON)
- No validation needed

**Cons:**
- Requires self-hosted models
- Not available in Claude/GPT-4 APIs
- Grammar authoring complexity

---

## Key Findings & Recommendations

### ✅ What Works Today

1. **Format E for input context** (proven, recommended)
   - Use in all query scenarios
   - 87.5% success rate, fastest response time
   - Significant token savings

2. **Prompt prefilling for Format E output** (Claude)
   - Works reasonably well with Claude 3.5/3.7
   - Requires custom validation
   - Accept ~5% failure rate

3. **Hybrid: Format E input → JSON output**
   - Best overall approach
   - Efficient input, validated output
   - Supported by all major LLMs

### ❌ What Doesn't Work

1. **Native Format E structured output** (not supported)
   - No API supports custom format schemas
   - Would need grammar-based approach (self-hosted only)

2. **OpenAI strict mode with Format E** (incompatible)
   - Strict mode is JSON-only
   - Can't define Format E as JSON schema

### 🔮 Future Possibilities

1. **Grammar-based APIs** (predicted within 1-2 years)
   - OpenAI/Anthropic may add CFG support
   - Would enable native Format E enforcement

2. **Custom format schemas** (uncertain)
   - Trend is toward JSON standardization
   - Market demand for lighter formats exists

---

## Practical Guidelines

### When to Use Format E

✅ **Always use for input context:**
```python
# Serialize graph to Format E
context = format_e_serializer.serialize(graph)

# Send to LLM
response = llm.query(f"Given this graph:\n\n{context}\n\nAnalyze...")
```

✅ **Consider for output when:**
- Using Claude (good prompt following)
- Token budget is very tight
- Human readability matters more than parsing
- You have robust validation logic

### When to Use JSON Structured Output

✅ **Always use when:**
- Schema validation is critical
- Using OpenAI with strict mode
- Building production systems
- Need type-safe parsing
- Integrating with typed languages

```python
# Get validated JSON from LLM
response = openai_client.create_structured_output(
    schema=graph_schema,
    prompt=f"Analyze this Format E graph:\n\n{format_e_context}"
)
```

---

## Conclusion

**Format E is excellent for LLM input but not ready for guaranteed structured output.**

**Recommended approach:**
1. Use **Format E for serializing graphs to LLM context** (proven winner)
2. Use **JSON structured outputs for LLM responses** (validated, type-safe)
3. Combine both for optimal efficiency and reliability

**Token savings:** Up to 69% on input context
**Reliability:** 100% on output validation (with JSON strict mode)

This hybrid approach delivers the best of both worlds: efficient input context and validated structured output.

---

## References

- [OpenAI Structured Outputs](https://openai.com/index/introducing-structured-outputs-in-the-api/)
- [Claude JSON Mode](https://docs.claude.com/en/docs/test-and-evaluate/strengthen-guardrails/increase-consistency)
- [LLM Token Efficiency Research](https://david-gilbertson.medium.com/llm-output-formats-why-json-costs-more-than-tsv-ebaf590bd541)
- [vLLM Structured Outputs](https://docs.vllm.ai/en/v0.8.2/features/structured_outputs.html)
- [Format E Benchmark Results](benchmark/results/reports/summary.md)
