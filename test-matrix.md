# Revised Test Matrix: LLM Communication Optimization

**Author:** andreas@siglochconsulting
**Version:** 2.0 (Vector Search Extended)
**Date:** 2025-10-17
**Schema Version:** 1.2.0

---

## Architecture Context

### **Three-Layer Model**

```
┌─────────────────────────────────────────────────────────┐
│                 External Systems Layer                   │
│            Neo4j, APIs, Other Databases                  │
│         (Standard JSON for inter-app comms)              │
└────────────────────┬────────────────────────────────────┘
                     │
                     │ JSON Import/Export Format
                     │ (Not optimized for LLM)
                     │ See: JSON-Graph-Import-Export-Format.md
                     │
┌────────────────────▼────────────────────────────────────┐
│               Application Layer                          │
│      Format Translation, Validation, Sync                │
└────────────────────┬────────────────────────────────────┘
                     │
                     │ GraphV3+ Format
                     │ (LLM-optimized serialization)
                     │ ⭐ THIS IS OUR FOCUS ⭐
                     │
┌────────────────────▼────────────────────────────────────┐
│                    LLM Layer                             │
│      Claude Code: Semantic Search + CRUD Ops             │
└─────────────────────────────────────────────────────────┘
```

### **Key Insight**

**The most expensive operation is LLM inference (time + cost).**

ClaudeGraph v3 is just **optimized LLM communication**. It can be extended to include all ontology elements (SYS, UC, ACTOR, FCHAIN, FUNC, REQ, TEST, MOD, SCHEMA) with all relationship types.

**Our goal:** Define GraphV3+ format for complete systems engineering ontology.

---

## Format Variants to Test

### **Baseline Formats (Full Graph Serialization)**

#### **Format A: Flat JSON (Baseline)**
```json
{
  "nodes": [
    {"id": "ParseInput.FN.001", "Name": "ParseInput", "Descr": "...", "Type": "FUNC"},
    {"id": "ValidateData.FN.002", "Name": "ValidateData", "Descr": "...", "Type": "FUNC"}
  ],
  "edges": [
    ["ParseInput.FN.001", "ValidateData.FN.002", "flow", "parsed data"]
  ]
}
```
- Full properties, 4-char type codes
- All nodes, then all edges
- No optimization

#### **Format B: Minimal JSON + 2-char codes**
```json
{
  "n": [
    {"i": "ParseInput.FN.001", "d": "Parses user input"},
    {"i": "ValidateData.FN.002", "d": "Validates data"}
  ],
  "e": [
    ["ParseInput.FN.001", "ValidateData.FN.002", "fl", "parsed data"]
  ]
}
```
- Abbreviated keys, 2-char type codes
- Eliminated redundant properties
- All nodes, then all edges

#### **Format C: Hybrid JSON (Nesting optimized)**
```json
{
  "nodes": [
    {"i": "AuthModule.MD.001", "d": "Authentication module"},
    {"i": "ParseInput.FN.001", "d": "Parses credentials"}
  ],
  "nesting": {
    "AuthModule.MD.001": {
      "al": ["ParseInput.FN.001", "ValidateToken.FN.002"]
    }
  },
  "edges": [
    ["User.AC.001", "ParseInput.FN.001", "fl", "credentials"]
  ]
}
```
- Separate nesting section (isNesting: true)
- Flat edges for non-nesting (isNesting: false)
- 2-char codes, minimal properties

---

### **GraphV3+ Formats (Optimized LLM Communication)**

#### **Format D: GraphV3+ Markdown (Full Ontology)**
```markdown
# System: AuthenticationSystem

## Use Cases
UC:UserLogin -> FC:LoginFlow

## Actors
AC:User{role:enum[admin,customer]}
AC:EmailService

## Function Chains
FC:LoginFlow -> FN:ValidateCredentials -> FN:CreateSession

## Functions
FN:ValidateCredentials(SC:UserCredentials) - Validates user credentials (ParseInput.FN.001)
FN:CreateSession(SC:SessionData) - Creates authenticated session (CreateSession.FN.002)

## Requirements
RQ:SecureLogin - System must securely authenticate users (SecureLogin.RQ.001)

## Tests
TS:LoginTest - Validates login flow (LoginTest.TS.001)

## Modules
MD:AuthModule -> FN:ValidateCredentials, FN:CreateSession

## Schemas
SC:UserCredentials{username:str, password:str, remember:bool?}
SC:SessionData{token:str, expires:datetime, user_id:int}

## Relationships
# Satisfy
FN:ValidateCredentials -> RQ:SecureLogin

# Verify
RQ:SecureLogin -> TS:LoginTest

# Allocate
MD:AuthModule -> FN:ValidateCredentials
MD:AuthModule -> FN:CreateSession

# Flow
AC:User -> FN:ValidateCredentials(SC:UserCredentials) -> FN:CreateSession(SC:SessionData) -> AC:User
```

**Characteristics:**
- ClaudeGraph v3 syntax extended for full ontology
- Inline flow chains using `->` notation
- Semantic IDs in parentheses for reference
- Grouped by node type
- ~8-10 tokens/element

---

#### **Format E: GraphV3+ Compact**
```markdown
## Nodes
SY:AuthSystem.001|UC:UserLogin.001|AC:User.001|FC:LoginFlow.001
FN:ValidateCredentials.001|FN:CreateSession.002
RQ:SecureLogin.001|TS:LoginTest.001|MD:AuthModule.001
SC:UserCredentials.001|SC:SessionData.002

## Flows
AC:User.001 → FN:ValidateCredentials.001(SC:UserCredentials.001) → FN:CreateSession.002(SC:SessionData.002) → AC:User.001

## Links
FN:ValidateCredentials.001 --sf→ RQ:SecureLogin.001
RQ:SecureLogin.001 --vf→ TS:LoginTest.001
MD:AuthModule.001 --al→ [FN:ValidateCredentials.001, FN:CreateSession.002]
```

**Characteristics:**
- Ultra-compact: pipe-separated nodes
- Arrow operators: `→` (flow), `--sf→` (satisfy), `--vf→` (verify), `--al→` (allocate)
- Inline arrays for 1:n relationships
- ~5-7 tokens/element

---

### **Vector Search Formats (Partial Graph Serialization)**

#### **Format F: Markdown Discovery + JSON CRUD**

**Step 1: Full graph as markdown (stored in context/files)**
```markdown
# AuthenticationSystem

## Functions
FN:ValidateCredentials (ParseInput.FN.001) - Validates user credentials
FN:CreateSession (CreateSession.FN.002) - Creates authenticated session
FN:CheckPermissions (CheckPerms.FN.003) - Checks user permissions

## Flows
AC:User → FN:ValidateCredentials → FN:CreateSession
FN:CheckPermissions → FN:ValidateCredentials
```

**Step 2: LLM query triggers vector search**
```
User: "Update authentication to require 2FA"
Claude: [Searches markdown, finds relevant functions]
Result: FN:ValidateCredentials (ParseInput.FN.001), FN:CreateSession (CreateSession.FN.002)
```

**Step 3: Request JSON subgraph for identified IDs**
```json
{
  "query": "subgraph",
  "ids": ["ParseInput.FN.001", "CreateSession.FN.002"]
}
```

**Step 4: Receive minimal JSON for CRUD**
```json
{
  "nodes": [
    {"i": "ParseInput.FN.001", "d": "Validates user credentials", "uuid": "..."},
    {"i": "CreateSession.FN.002", "d": "Creates authenticated session", "uuid": "..."}
  ],
  "edges": [
    ["ParseInput.FN.001", "CreateSession.FN.002", "fl", "validated user"]
  ]
}
```

**Characteristics:**
- Markdown for semantic discovery (full graph)
- JSON for structured operations (working set only)
- Token cost scales with working set, not full graph
- Requires two-phase retrieval

---

#### **Format G: Indexed Markdown (Section-based retrieval)**

**Full graph stored in sections:**
```markdown
<!-- SECTION: Authentication -->
## Functions
FN:ValidateCredentials (ParseInput.FN.001) - Validates user credentials
FN:CreateSession (CreateSession.FN.002) - Creates authenticated session

<!-- SECTION: Authorization -->
## Functions
FN:CheckPermissions (CheckPerms.FN.003) - Checks user permissions
FN:GrantAccess (GrantAccess.FN.004) - Grants resource access
```

**LLM query retrieves relevant sections:**
```
User: "Show authentication functions"
Claude: [Retrieves SECTION: Authentication]
Returns: Only ParseInput.FN.001, CreateSession.FN.002
```

**Characteristics:**
- Pre-chunked graph by domain/module
- Section-based retrieval (no vector search needed)
- Deterministic context loading
- ~10-15 tokens/element (only loaded sections)

---

## Test Matrix

### **Dimension 1: Format Type**
- **A:** Flat JSON (baseline)
- **B:** Minimal JSON + 2-char
- **C:** Hybrid JSON (nesting)
- **D:** GraphV3+ Markdown (full)
- **E:** GraphV3+ Compact
- **F:** Vector Search + JSON CRUD
- **G:** Indexed Markdown

### **Dimension 2: Graph Characteristics**

| Graph ID | Size (nodes) | Nesting % | Flow Chains | Complexity |
|----------|-------------|-----------|-------------|------------|
| G1 | 50 | 20% | 5 chains | Simple |
| G2 | 100 | 40% | 10 chains | Medium |
| G3 | 150 | 60% | 15 chains | Complex |

**Nesting %:** Proportion of nesting relationships (compose, satisfy, allocate) vs non-nesting (flow, verify, relation)

### **Dimension 3: Query Types**

| Query ID | Type | Description | Expected Scope |
|----------|------|-------------|----------------|
| Q1 | Dependency | "What does ParseInput depend on?" | 5-10 nodes |
| Q2 | Impact | "What breaks if I change ValidateData?" | 15-30 nodes |
| Q3 | Flow Trace | "Show data flow from User to Database" | 8-15 nodes |
| Q4 | Requirements | "What requirements does AuthModule satisfy?" | 10-20 nodes |
| Q5 | Update | "Rename ParseInput to ValidateInput" | 1 node + edges |
| Q6 | Create | "Add new function ValidateToken" | 1 node + 3-5 edges |
| Q7 | Delete | "Remove function CheckPermissions" | 1 node + cascade |
| Q8 | Validation | "Check if this violates ontology rules" | Full context |

---

## Complete Test Matrix

| Test ID | Format | Graph | Query | Success Metrics |
|---------|--------|-------|-------|----------------|
| **Baseline Tests (Full Serialization)** |
| T1 | A (Flat JSON) | G2 (100) | Q1 (Dependency) | Input tokens, output tokens, accuracy, response time |
| T2 | B (Minimal JSON) | G2 (100) | Q1 (Dependency) | Token savings vs T1, accuracy |
| T3 | C (Hybrid JSON) | G2 (100) | Q1 (Dependency) | Token savings vs T2, accuracy |
| T4 | D (GraphV3+ MD) | G2 (100) | Q1 (Dependency) | Token savings vs T3, accuracy |
| T5 | E (GraphV3+ Compact) | G2 (100) | Q1 (Dependency) | Token savings vs T4, accuracy |
| **CRUD Operation Tests** |
| T6 | B (Minimal JSON) | G2 (100) | Q5 (Update) | Round-trip correctness, tokens |
| T7 | C (Hybrid JSON) | G2 (100) | Q5 (Update) | Round-trip correctness, tokens |
| T8 | D (GraphV3+ MD) | G2 (100) | Q5 (Update) | Round-trip correctness, tokens |
| T9 | B (Minimal JSON) | G2 (100) | Q6 (Create) | Ontology compliance, tokens |
| T10 | D (GraphV3+ MD) | G2 (100) | Q6 (Create) | Ontology compliance, tokens |
| **Vector Search Tests (Partial Serialization)** ⭐ NEW |
| T11 | F (Vector + JSON) | G2 (100) | Q1 (Dependency) | Subgraph size, total tokens (discovery + CRUD) |
| T12 | F (Vector + JSON) | G3 (150) | Q2 (Impact) | Subgraph size, total tokens |
| T13 | F (Vector + JSON) | G2 (100) | Q5 (Update) | 2-phase token cost, accuracy |
| T14 | G (Indexed MD) | G2 (100) | Q1 (Dependency) | Section retrieval accuracy, tokens |
| T15 | G (Indexed MD) | G3 (150) | Q4 (Requirements) | Section retrieval accuracy, tokens |
| **Scaling Tests** |
| T16 | B (Minimal JSON) | G3 (150) | Q2 (Impact) | Token scaling, accuracy |
| T17 | D (GraphV3+ MD) | G3 (150) | Q2 (Impact) | Token scaling, accuracy |
| T18 | F (Vector + JSON) | G3 (150) | Q2 (Impact) | Subgraph scaling, total tokens |
| **Complexity Tests** |
| T19 | D (GraphV3+ MD) | G3 (150, 60% nesting) | Q8 (Validation) | Full context required, accuracy |
| T20 | F (Vector + JSON) | G3 (150, 60% nesting) | Q8 (Validation) | Can validation work with partial context? |
| **LLM Comprehension Tests** ⭐ CRITICAL |
| T21 | B (Minimal JSON) | G2 (100) | Q1 (Dependency) | LLM accuracy score (correct nodes identified) |
| T22 | D (GraphV3+ MD) | G2 (100) | Q1 (Dependency) | LLM accuracy score vs T21 |
| T23 | E (GraphV3+ Compact) | G2 (100) | Q1 (Dependency) | LLM accuracy score vs T22 |

---

## Success Metrics

### **Primary Metrics**

| Metric | Measurement | Target |
|--------|-------------|--------|
| **Input Tokens** | Count of tokens in context | ≤ 1,500 for 100-node graph |
| **Output Tokens** | Count of tokens in response | ≤ 200 for typical query |
| **Total Cost** | Input + Output tokens | Minimize |
| **Accuracy** | % of correct nodes/edges returned | ≥ 95% |
| **Round-trip Fidelity** | Graph unchanged after read→write | 100% |
| **Ontology Compliance** | Validation rules pass | 100% |

### **Secondary Metrics**

| Metric | Measurement | Target |
|--------|-------------|--------|
| **Response Time** | LLM inference latency | < 5 seconds |
| **Subgraph Size** (Vector search) | Nodes retrieved | ≤ 30 for typical query |
| **Discovery Accuracy** (Vector search) | % relevant nodes found | ≥ 90% |
| **False Positives** (Vector search) | % irrelevant nodes retrieved | ≤ 10% |

### **LLM Comprehension Score**

Manual evaluation of LLM responses:
- **5/5:** Perfect understanding, correct operations
- **4/5:** Minor clarification needed
- **3/5:** Partial understanding, some errors
- **2/5:** Significant misinterpretation
- **1/5:** Failed to parse format

---

## Vector Search Test Workflow

### **Phase 1: Discovery**

**Input:** User query + Full markdown graph (stored in file/context)
```
User: "Show all functions related to authentication"
```

**Claude's internal process:**
1. Vector search identifies relevant sections
2. Extracts semantic IDs: `ParseInput.FN.001`, `CreateSession.FN.002`, `ValidateToken.FN.003`

**Output:** List of semantic IDs

### **Phase 2: Subgraph Retrieval**

**Request to application layer:**
```json
{
  "command": "get_subgraph",
  "ids": ["ParseInput.FN.001", "CreateSession.FN.002", "ValidateToken.FN.003"],
  "include_neighbors": true,
  "depth": 1
}
```

**Response (minimal JSON):**
```json
{
  "nodes": [
    {"i": "ParseInput.FN.001", "d": "...", "uuid": "..."},
    {"i": "CreateSession.FN.002", "d": "...", "uuid": "..."},
    {"i": "ValidateToken.FN.003", "d": "...", "uuid": "..."},
    {"i": "AuthModule.MD.001", "d": "..."} // neighbor
  ],
  "edges": [...]
}
```

### **Phase 3: CRUD Operation**

LLM performs operation on subgraph JSON, returns modified structure.

**Measurement:** Total tokens = Discovery (markdown) + Retrieval (JSON) + Operation (JSON response)

---

## Expected Results

### **Hypothesis 1: GraphV3+ markdown wins for readability**
- **D (GraphV3+ MD)** will have highest LLM comprehension scores
- **E (GraphV3+ Compact)** will have lowest tokens but lower comprehension

### **Hypothesis 2: Vector search wins for large graphs**
- **F (Vector + JSON)** will have lowest total tokens for graphs > 100 nodes
- Subgraph size stays constant (~20-30 nodes) regardless of full graph size

### **Hypothesis 3: Hybrid format wins for CRUD**
- **C (Hybrid JSON)** will have best round-trip fidelity
- **D (GraphV3+ MD)** may have parsing ambiguity for complex updates

### **Hypothesis 4: Full serialization required for validation**
- **Q8 (Validation)** queries will fail with vector search (partial context)
- Full context formats (A-E) required for ontology rule checking

### **Hypothesis 5: Token cost hierarchy**
```
Full Serialization:
E (GraphV3+ Compact) < D (GraphV3+ MD) < C (Hybrid JSON) < B (Minimal JSON) < A (Flat JSON)

Vector Search (large graphs):
F (Vector + JSON) < G (Indexed MD) < < < All full serialization formats
```

---

## Implementation Notes

### **Test Data Generation**
1. Export from Neo4j: 3 graphs (50, 100, 150 nodes)
2. Vary nesting density by selecting appropriate subgraphs
3. Ensure all graphs satisfy ontology rules

### **Serialization Scripts**
- `serialize_format_a.py` through `serialize_format_g.py`
- Each takes JSON export, outputs format variant
- Validate output against ontology schema

### **LLM Test Execution**
```bash
# Full serialization tests
for format in A B C D E; do
  for graph in G1 G2 G3; do
    for query in Q1 Q2 Q3 Q4 Q5 Q6 Q7 Q8; do
      run_test.py --format $format --graph $graph --query $query
    done
  done
done

# Vector search tests
for graph in G1 G2 G3; do
  for query in Q1 Q2 Q3 Q4 Q5; do
    run_vector_test.py --graph $graph --query $query
  done
done
```

### **Metrics Collection**
All tests output structured JSON:
```json
{
  "test_id": "T11",
  "format": "F",
  "graph": "G2",
  "query": "Q1",
  "metrics": {
    "discovery_tokens": 150,
    "subgraph_nodes": 8,
    "crud_tokens": 120,
    "total_tokens": 270,
    "response_tokens": 45,
    "accuracy": 0.95,
    "comprehension_score": 5,
    "response_time_ms": 2341
  }
}
```

---

## Next Steps

1. ✅ **Test matrix defined** (this document)
2. ⏭ **Generate test graphs** (G1, G2, G3 from Neo4j)
3. ⏭ **Implement serializers** (formats A-G)
4. ⏭ **Create test queries** (Q1-Q8 prompt templates)
5. ⏭ **Execute test suite** (automated batch)
6. ⏭ **Analyze results** (aggregate metrics, identify winner)
7. ⏭ **Document findings** (update requirements.md with recommendations)

**Total estimated time:** ~12 hours (increased due to vector search complexity)
