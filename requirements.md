# Graph Serialization for LLM Context: Requirements & Constraints

**Author:** andreas@siglochconsulting
**Version:** 2.0 (Simplified)
**Date:** 2025-10-17
**Schema Version:** 1.2.0

---

## Project Context

### Use Case
Enable LLMs to perform **deterministic and non-deterministic CRUD operations** on large systems engineering graphs by providing sufficient context within token budget constraints.

### Scope
This project validates **baseline data format strategies** as an enabler for future graph-aware applications. Focus is on **format evaluation**, not implementation of production systems.

### Success Criterion
Identify optimal serialization format that balances:
- Token efficiency (target: ≤12 tokens/node)
- Human and LLM readability
- CRUD operation completeness
- Ontology constraint enforcement

---

## Core Requirements

### R1: Token Efficiency
**R1.1** Minimize tokens per node while maintaining semantic clarity
**R1.2** Target: ≤12 tokens/node for minimal viable representation
**R1.3** Support graphs of 50-500 nodes within typical LLM context windows (8K-200K tokens)
**R1.4** Optimize for repeated reference patterns (IDs appear multiple times in edges)
**R1.5** Leverage 2-character type codes from [ontology_schema.json](ontology_schema.json) v1.2.0

### R2: Semantic Readability
**R2.1** IDs must be self-documenting for both LLM and human readers
**R2.2** Support pattern-based filtering (e.g., "all .FN. nodes", "ParseInput.*")
**R2.3** Enable collision-free identification across node types
**R2.4** Natural sorting and grouping by semantic properties
**R2.5** Two-character type codes balance clarity and brevity

### R3: CRUD Operation Support

#### R3.1 Read Operations
- Dependency queries: "What does X depend on?"
- Impact analysis: "What is affected if X changes?"
- Path finding: "Trace flow from Actor A to Actor B"
- Relationship queries: "What requirements does function X satisfy?"
- Hierarchical queries: "Show all functions in module Y"

#### R3.2 Create Operations
- Add new nodes with semantic IDs
- Create relationships using semantic ID references
- Maintain ontology constraints during insertion
- Auto-generate counters for name collision avoidance

#### R3.3 Update Operations
- Modify node properties (Name, Descr, Type-specific fields)
- Update relationship properties (FlowDescr, FlowDef)
- Rename nodes while preserving ID integrity
- Validate ontology rules after modifications

#### R3.4 Delete Operations
- Remove nodes and cascade delete orphaned relationships
- Validate ontology rules after deletion (e.g., FUNC still has ≥1 REQ)
- Maintain graph connectivity constraints

### R4: Ontology Constraint Enforcement
**R4.1** All operations must respect [ontology_schema.json](ontology_schema.json) rules
**R4.2** Node types with 2-char codes:
- **SY** (SYS): System containers
- **UC** (UC): Use cases
- **AC** (ACTOR): External entities
- **FC** (FCHAIN): Function chains
- **FN** (FUNC): Functions
- **RQ** (REQ): Requirements
- **TS** (TEST): Verification/validation
- **MD** (MOD): Modules (physical allocation)
- **SC** (SCHEMA): Global data structure definitions

**R4.3** Relationship types with 2-char codes:
- **cp** (compose): Composition/nesting (isNesting: true)
- **fl** (flow): Functional dependency chains (isNesting: false)
- **sf** (satisfy): Specification relationships (isNesting: true)
- **vf** (verify): Testing relationships (isNesting: false)
- **al** (allocate): Physical allocation (isNesting: true)
- **rl** (relation): Generic relationships (isNesting: false)

**R4.4** Connectivity rules (see Constraints section)

### R5: ID Strategy
**R5.1** Format: `{Name}.{TypeCode}.{Counter}` (Semantic IDs)
**R5.2** Examples:
- `ParseInput.FN.001` (Function)
- `AuthModule.MD.001` (Module)
- `UserConfig.SC.001` (Schema)
- `ParseInput.RQ.001` (Requirement - same name, different type, no collision)

**R5.3** Bidirectional mapping to Neo4j UUIDs for persistence
**R5.4** Counter ensures uniqueness within (Name, Type) pairs
**R5.5** Type codes sourced from ontology schema `code` property

### R6: 1:n Relationship Optimization ⭐ CRITICAL

#### Background
LLM reading flow is disrupted by "all nodes first, then all edges" pattern when relationships have high parent-to-children ratios (e.g., 1 module allocates 20 functions).

#### Requirements
**R6.1** Optimize for nesting relationships (`isNesting: true`):
- compose: UC→FCHAIN, FCHAIN→FUNC, SYS→MOD
- satisfy: FUNC→REQ
- allocate: MOD→FUNC

**R6.2** Minimize redundancy in repeated parent references
**R6.3** Support natural LLM reading flow: understand parent context → children → relationships
**R6.4** Distinguish nesting (1:n typical) from non-nesting (1:1 typical) relationships using ontology `isNesting` property

#### Format Options to Evaluate

**Option A: Flat edges (baseline)**
```json
{
  "nodes": [
    {"i": "AuthModule.MD.001", "d": "Authentication module"},
    {"i": "ParseInput.FN.001", "d": "Parses credentials"},
    {"i": "ValidateToken.FN.002", "d": "Validates JWT"}
  ],
  "edges": [
    ["AuthModule.MD.001", "ParseInput.FN.001", "al"],
    ["AuthModule.MD.001", "ValidateToken.FN.002", "al"]
  ]
}
```
- ✅ Simple parsing
- ❌ Redundant parent IDs in edges
- ❌ Disrupted reading flow

**Option B: Hierarchical blocks (nesting relationships only)**
```json
{
  "blocks": [
    {
      "parent": {"i": "AuthModule.MD.001", "d": "Authentication module"},
      "allocates": [
        {"i": "ParseInput.FN.001", "d": "Parses credentials"},
        {"i": "ValidateToken.FN.002", "d": "Validates JWT"}
      ]
    }
  ],
  "edges": [
    ["User.AC.001", "ParseInput.FN.001", "fl", "credentials"],
    ["ParseInput.FN.001", "ValidateToken.FN.002", "fl", "token"]
  ]
}
```
- ✅ Natural reading flow
- ✅ Reduced redundancy (~33% token savings on nesting edges)
- ❌ More complex parsing
- ⚠️ Nodes appear in multiple locations

**Option C: Hybrid (blocks + flat edges)**
```json
{
  "nodes": [
    {"i": "AuthModule.MD.001", "d": "Authentication module"},
    {"i": "ParseInput.FN.001", "d": "Parses credentials"},
    {"i": "ValidateToken.FN.002", "d": "Validates JWT"}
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
- ✅ Clear separation
- ✅ Nodes defined once
- ✅ Token savings on nesting edges
- ⚠️ Three-section structure

---

## Constraints

### C1: Ontology Rules (from [ontology_schema.json](ontology_schema.json) v1.2.0)

#### C1.1 Naming
- PascalCase, max 25 characters
- Must start with uppercase letter

#### C1.2 Connectivity
- **No isolated nodes:** Every node must have ≥1 link
- **Functions require:**
  - ≥1 REQ (satisfy relationship)
  - ≥1 input and ≥1 output (ACTOR or FUNC via flow)
  - Exactly 1 MOD allocation (allocate relationship)
- **Flow chains:** ACTOR → FUNC → ... → ACTOR (min 1 FUNC)
- **Flow cycles:** Must have exit paths
- **Requirements require:** ≥1 TEST (verify relationship)
- **Leaf use cases require:** ≥1 composed ACTOR
- **External data structures require:** SCHEMA node definition

#### C1.3 Valid Relationships (by isNesting property)

**Nesting Relationships** (`isNesting: true`):
- **compose (cp):** SYS→SYS, SYS→UC, UC→UC, UC→ACTOR, UC→FCHAIN, FCHAIN→ACTOR, FCHAIN→FUNC, SYS→MOD
- **satisfy (sf):** SYS→REQ, REQ→REQ, UC→REQ, FUNC→REQ
- **allocate (al):** MOD→FUNC

**Non-Nesting Relationships** (`isNesting: false`):
- **flow (fl):** ACTOR→FUNC, FUNC→FUNC, FUNC→ACTOR (requires FlowDescr, FlowDef properties)
- **verify (vf):** TEST→TEST, REQ→TEST
- **relation (rl):** *→* (any to any, including SCHEMA→FUNC)

### C2: Neo4j Compatibility
**C2.1** UUIDs remain canonical identifiers in database
**C2.2** Semantic IDs generated for LLM serialization only
**C2.3** SCHEMA.Struct field: flat pipe-separated format (`field:type|nested.field:type`)
**C2.4** No nested objects in node properties

### C3: Format Testing Matrix
**C3.1** Graph sizes: 50, 100, 150 nodes (scaling validation)
**C3.2** Nesting densities: 20%, 40%, 60% (proportion of nesting vs non-nesting relationships)
**C3.3** Query types: Dependency, Impact, Flow trace, Update operations
**C3.4** Test all format variants against same query set

### C4: LLM Interaction Patterns
**C4.1** Natural reading order: context → query → response
**C4.2** Support partial graph updates (edit subset, return modified JSON)
**C4.3** Enable validation responses ("This violates rule X")
**C4.4** Allow incremental context building (add nodes to existing graph)

### C5: Token Budget Constraints
**C5.1** Reserve 20% context window for prompt/response overhead
**C5.2** Typical budgets with ≤12 tokens/node target:
- 8K context: ~6.4K usable → 530 nodes
- 32K context: ~25.6K usable → 2,130 nodes
- 200K context: ~160K usable → 13,300 nodes

### C6: Format Requirements
**C6.1** Support round-trip serialization (JSON → LLM → JSON)
**C6.2** Preserve UUID mapping for Neo4j sync
**C6.3** Support both compact (minimal whitespace) and readable (formatted) modes
**C6.4** Enable diff-friendly output for version control

---

## Optimization Strategies

### OPT-1: Two-Character Type Codes ✅ IMPLEMENTED
**Status:** Added to [ontology_schema.json](ontology_schema.json) v1.2.0

**Examples:**
- `ParseInput.FUNC.001` → `ParseInput.FN.001` (20% ID token reduction)
- Full type mapping in ontology `code` properties

**Trade-off:** Slight readability reduction for significant token savings

---

### OPT-2: Property Abbreviation

**Minimal mode (read-only queries):**
```json
{"i": "ParseInput.FN.001", "d": "Parses user input"}
```
- Eliminated: `Name` (redundant with ID), `Type` (redundant with ID), `uuid` (not needed for queries)
- ~25% reduction on node properties

**Full mode (CRUD operations):**
```json
{
  "id": "ParseInput.FN.001",
  "Name": "ParseInput",
  "Descr": "Parses user input",
  "uuid": "550e8400-e29b-41d4-..."
}
```
- Needed for update/delete operations requiring UUID mapping

**Recommendation:** Context-dependent serialization modes

---

### OPT-3: Nesting Relationship Grouping

**Token savings calculation (100-node graph, 40% nesting relationships):**
- Flat format: `["parent", "child", "type"]` × 40 = ~600 tokens
- Block format: Parent ID once + child array = ~400 tokens
- **Savings: ~33%** on nesting edges

**Implementation guideline:** Use ontology `isNesting` property to determine serialization strategy

---

## Open Questions for Format Evaluation

### Q1: Type Code Length ⭐ CRITICAL
**Options:**
- A) Full names: `FUNC` (~1 token, very clear)
- B) Two-char: `FN` (~0.8 tokens, reasonably clear) ✅ IMPLEMENTED
- C) Single-char: `F` (~0.5 tokens, cryptic)

**Test method:** Same query across formats, measure LLM accuracy + response quality

**Hypothesis:** Two-char is optimal balance

---

### Q2: Nesting Serialization Strategy ⭐ CRITICAL
**Options:**
- A) Pure flat: All nodes, then all edges (baseline)
- B) Pure blocks: Logical grouping (parent + children + local edges)
- C) Hybrid: Blocks for nesting, flat for non-nesting

**Test method:** Generate graphs with varying nesting density (20%, 40%, 60%), measure:
- Token count
- Query accuracy ("List all functions in AuthModule")
- Edit round-trip correctness

**Hypothesis:** Hybrid format wins (best of both worlds)

---

### Q3: Property Verbosity
**Options:**
- A) Always minimal: `{"i": "...", "d": "..."}`
- B) Always full: `{"id": "...", "Name": "...", "Descr": "...", "uuid": "..."}`
- C) Context-dependent: Minimal for read queries, full for CRUD operations

**Test method:** Same graph in 3 modes, execute:
- Read query: "List dependencies" → expect minimal mode wins
- Update query: "Rename ParseInput to ParseUserInput" → expect full mode wins

**Hypothesis:** Context-dependent optimization is optimal

---

### Q4: Edge Property Handling
Flow relationships require `FlowDescr` + `FlowDef` (can be verbose).

**Options:**
- A) Inline: `["A", "B", "fl", "FlowDescr", "FlowDef"]`
- B) Abbreviated: `["A", "B", "fl", "desc"]` (omit FlowDef if redundant)
- C) Named edges: `{"id": "Flow.fl.001", "from": "A", "to": "B", "desc": "...", "def": "..."}`

**Test method:** Compare token costs for graphs with 20-30% flow relationships

---

## Test Matrix (Simplified)

| Test ID | Format Variant | Graph Size | Nesting % | Query Type | Success Metrics |
|---------|---------------|------------|-----------|------------|----------------|
| T1 | Flat/Full/4char | 100 | 40% | Dependency | Tokens, accuracy (baseline) |
| T2 | Flat/Full/2char | 100 | 40% | Dependency | Tokens, accuracy |
| T3 | Hybrid/Full/2char | 100 | 40% | Dependency | Tokens, accuracy |
| T4 | Hybrid/Minimal/2char | 100 | 40% | Dependency | Tokens, accuracy |
| T5 | Hybrid/Minimal/2char | 100 | 40% | Read query | Token efficiency |
| T6 | Hybrid/Full/2char | 100 | 40% | Update (rename) | Round-trip correctness |
| T7 | Hybrid/Minimal/2char | 150 | 60% | Impact analysis | Tokens, accuracy |
| T8 | Hybrid/Minimal/2char | 50 | 20% | Flow trace | Accuracy |

**Goal:** Identify winning combination of:
- Nesting strategy (flat/block/hybrid)
- Property verbosity (minimal/full)
- Type codes (4char/2char)

---

## Next Steps (Prioritized)

### Step 1: Define Format Specifications ⏭ NEXT
**Duration:** 2 hours
**Deliverable:** Detailed specifications for 3 primary format variants:
- Format A: Flat + Full properties + 2-char codes
- Format B: Hybrid + Minimal properties + 2-char codes
- Format C: Blocks + Context-dependent properties + 2-char codes

### Step 2: Generate Test Graphs
**Duration:** 1 hour
**Tasks:**
- Export from Neo4j: 50, 100, 150 nodes
- Vary nesting density: 20%, 40%, 60%
- Generate semantic IDs with 2-char codes
- Create bidirectional UUID mapping

### Step 3: Serialize All Variants
**Duration:** 1 hour
**Tasks:**
- Implement serializers for formats A, B, C
- Output to `formats/{variant}/graph_{size}_{density}.json`
- Validate against ontology schema

### Step 4: Execute LLM Tests
**Duration:** 2 hours
**Tasks:**
- 3 query types per format: Dependency, Impact, Update
- Measure: input tokens, output tokens, accuracy, response quality
- Capture all metrics in structured JSON

### Step 5: Analysis & Report
**Duration:** 1 hour
**Tasks:**
- Aggregate metrics into comparison table
- Identify optimal format combination
- Document trade-offs and recommendations
- Update this requirements document with findings

**Total Estimated Time:** ~7 hours

---

## Non-Goals (Out of Scope)

❌ Production-ready application implementation
❌ Real-time Neo4j synchronization
❌ Multi-user collaboration features
❌ Graph visualization tooling
❌ Performance optimization beyond format selection
❌ UI/rendering considerations (nesting semantics are for validation/visualization only)

---

## Architecture Overview: Three-Layer Model

### **Critical Insight: LLM Communication is the Bottleneck**

The most time and cost-consuming operation is **LLM inference**. Our focus is exclusively on **optimizing LLM communication**, not inter-application protocols.

```
┌─────────────────────────────────────────────────────────┐
│                    External Systems                      │
│              (Neo4j, APIs, Databases)                    │
└────────────────────┬────────────────────────────────────┘
                     │
                     │ Standard JSON
                     │ (Inter-app communication)
                     │ Not our focus
                     │
┌────────────────────▼────────────────────────────────────┐
│               Application Layer                          │
│           (Import/Export, Validation)                    │
└────────────────────┬────────────────────────────────────┘
                     │
                     │ GraphV3+ Format
                     │ (LLM-optimized serialization)
                     │ ⭐ OUR FOCUS ⭐
                     │
┌────────────────────▼────────────────────────────────────┐
│                  LLM Layer                               │
│     (Claude Code, semantic search, CRUD ops)             │
└─────────────────────────────────────────────────────────┘
```

### **GraphV3+ Philosophy**

ClaudeGraph v3 demonstrates **optimized LLM communication**. It can be extended to include:
- All node types (SYS, UC, ACTOR, FCHAIN, FUNC, REQ, TEST, MOD, SCHEMA)
- All relationship types (compose, flow, satisfy, verify, allocate, relation)
- Full ontology compliance (connectivity rules, constraints)

**Key principle:** GraphV3+ = ClaudeGraph v3 syntax + complete systems engineering ontology

### **Layer Responsibilities**

**External Systems → Application (JSON):**
- Standard import/export format (see JSON-Graph-Import-Export-Format.md)
- Full UUIDs, complete properties
- Database-agnostic
- **Not optimized for LLM** (verbosity acceptable)

**Application → LLM (GraphV3+):**
- Token-optimized serialization
- Semantic IDs (not UUIDs)
- Abbreviated properties
- **Optimized for LLM inference cost**

---

## Summary

This document consolidates requirements for evaluating graph serialization formats optimized for LLM token efficiency. Key simplifications:

1. **2-character type codes** added to ontology schema (v1.2.0)
2. **Nesting vs non-nesting** distinction sufficient at serialization level (no cardinality property needed)
3. **Context-dependent verbosity** (minimal for reads, full for CRUD)
4. **Three-layer architecture:** External systems (JSON) ↔ App layer ↔ LLM (GraphV3+)
5. **Vector search hypothesis:** Let Claude find relevant subgraphs, serialize only working set
6. **GraphV3+ = ClaudeGraph v3 + full ontology support**

Next action: See [test-matrix.md](test-matrix.md) for comprehensive evaluation plan including vector search.
