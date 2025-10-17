# Graph Serialization for LLM: Final Approach

**Author:** andreas@siglochconsulting
**Date:** 2025-10-17
**Status:** Ready for testing (Option C)

---

## Overview

This project evaluates optimal serialization formats for LLM-based CRUD operations on systems engineering graphs. After analysis and simplification, we've identified **three formats** for testing: one baseline and two optimized formats.

---

## Format Specifications

### **Format A: Flat JSON** (Baseline)

**Purpose:** Baseline comparison - standard JSON with full properties.

**Syntax:**
```json
{
  "nodes": [
    {
      "id": "ValidateCreds.FN.001",
      "Name": "ValidateCredentials",
      "Type": "FUNC",
      "Descr": "Validates user credentials against database"
    }
  ],
  "edges": [
    {
      "from": "AuthModule.MD.001",
      "to": "ValidateCreds.FN.001",
      "type": "allocate"
    }
  ]
}
```

**Token efficiency:** ~1,800 tokens for 100-node graph

**Characteristics:**
- Full property names (no abbreviations)
- Verbose edge objects
- Type information redundant with semantic ID
- Standard JSON structure

---

### **Format C2: Unified JSON** (Optimized JSON)

**Key innovation:** Unified edge syntax for 1:1 and 1:n relationships using arrays.

**Syntax:**
```json
{
  "nodes": [
    {"i": "ValidateCreds.FN.001", "d": "Validates user credentials"},
    {"i": "AuthModule.MD.001", "d": "Authentication module"}
  ],
  "edges": [
    ["AuthModule.MD.001", ["ValidateCreds.FN.001", "CreateSession.FN.002"], "al"],
    ["User.AC.001", "ValidateCreds.FN.001", "fl", "credentials"]
  ]
}
```

**Token efficiency:** ~1,200 tokens for 100-node graph (33% savings vs Format A)

**Benefits:**
- Unified syntax (array in position 2 = 1:n)
- Abbreviated property names
- Eliminated redundant Type field
- Simpler LLM instructions

**Detailed specification:** [format-c-improved.md](format-c-improved.md)

---

### **Format D: GraphV3+ Simplified** (Optimized Markdown)

**Key innovation:** Removed redundant type prefixes (semantic IDs already encode type).

**Syntax:**
```markdown
## Functions
ValidateCreds.FN.001 - Validates user credentials
CreateSession.FN.002 - Creates authenticated session

## Relationships
### Flows
User.AC.001 → ValidateCreds.FN.001 → CreateSession.FN.002 → User.AC.001

### Allocation
AuthModule.MD.001 --al→ [ValidateCreds.FN.001, CreateSession.FN.002]
```

**Token efficiency:** ~1,120 tokens for 100-node graph (38% savings vs Format A)

**Benefits:**
- Human-readable and editable
- Git-friendly (text diffs)
- Most token-efficient format
- Native semantic ID format

**Detailed specification:** [format-graphv3plus.md](format-graphv3plus.md)

---

### **Subgraph Strategy** (Not a Format)

**Key principle:** Caller identifies relevant context, serializes only subgraph using C2 or D.

**Workflow:**
```
User: "Update authentication module"
    ↓
Caller: Extracts AuthModule + allocated functions + requirements (20 nodes)
    ↓
Serialize using Format C2 or D
    ↓
LLM: Receives subgraph, performs CRUD
    ↓
Caller: Syncs changes back to Neo4j
```

**Token efficiency:** Linear scaling - 20% of nodes = 20% of tokens

**When to use:** Graphs > 100 nodes where only local context is needed.

**Detailed workflow:** [format-f-simplified.md](format-f-simplified.md)

---

## Simplified Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Neo4j (Source of Truth)               │
│             Full graph with UUIDs + semantic IDs          │
└────────────────────┬────────────────────────────────────┘
                     │
                     │ Standard JSON (inter-app protocol)
                     │ Not token-optimized
                     │
┌────────────────────▼────────────────────────────────────┐
│              Application / Caller Layer                  │
│    Context selection, format translation, validation     │
└────────────────────┬────────────────────────────────────┘
                     │
                     │ Format C2 (JSON) or Format D (Markdown)
                     │ ⭐ Token-optimized for LLM
                     │
┌────────────────────▼────────────────────────────────────┐
│                     LLM Layer                            │
│          Claude performs CRUD operations                 │
└─────────────────────────────────────────────────────────┘
```

**Scope:** This project focuses exclusively on the **Application ↔ LLM layer** (most expensive operation).

---

## Key Simplifications

### **1. Removed Redundant Type Prefixes (GraphV3+)**

**Before:** `FN:ValidateCredentials(ValidateCreds.FN.001)`
**After:** `ValidateCreds.FN.001`

**Rationale:** Semantic ID already encodes type (`{Name}.{TypeCode}.{Counter}`), so prefix is redundant.

**Token savings:** ~20%

### **2. Unified Edge Syntax (Format C2)**

**Before:** Separate `nesting` and `edges` sections
**After:** Single `edges` array with array syntax for 1:n

**Rationale:** Same pattern for all relationships (array = multiple targets).

**Token savings:** ~40% on nesting relationships

### **3. Caller-Managed Context (Format F)**

**Before:** LLM vector search + automatic subgraph discovery
**After:** Caller provides scoped subgraph explicitly

**Rationale:** Context selection is a problem-solving task, not an LLM task.

**Benefits:** Simpler, more flexible, LLM-agnostic

---

## Token Efficiency Summary

| Format | 100-Node Graph | 200-Node Graph | Best For |
|--------|----------------|----------------|----------|
| **Format A** | 1,800 tokens | 3,600 tokens | Baseline comparison |
| **Format C2** | **1,200 tokens** | **2,400 tokens** | Best JSON ✅ |
| **Format D** | **1,120 tokens** | **2,240 tokens** | Best overall ✅ |
| **Subgraph (20 nodes)** | 240 tokens (C2) | 240 tokens (C2) | Large graphs |

**Savings:**
- Format C2 vs A: **33% reduction**
- Format D vs A: **38% reduction**
- Subgraph strategy: **80-90% reduction** for localized operations on large graphs

---

## Test Plan (Option C - Simplified)

### **Objective**
Validate token costs and LLM comprehension for baseline vs optimized formats.

### **Test Setup**

**Test Graphs:**
- **G1:** 100-node graph with 40% nesting relationships
- **G2:** 200-node graph with 40% nesting relationships

**Formats to test:**
1. **Format A:** Flat JSON (baseline)
2. **Format C2:** Unified JSON (optimized)
3. **Format D:** GraphV3+ Simplified (optimized markdown)

**Query types:**
1. **Q1 (Dependency):** "What does ValidateCreds.FN.001 depend on?"
2. **Q2 (Update):** "Rename ValidateCreds.FN.001 to AuthenticateUser.FN.001"
3. **Q3 (Impact):** "What is affected if ValidateCreds.FN.001 changes?"

### **Test Matrix**

| Test | Format | Graph | Query | Expected Input Tokens | Success Criteria |
|------|--------|-------|-------|----------------------|------------------|
| T1 | A | G1 (100) | Q1 | ~1,800 | Baseline accuracy |
| T2 | C2 | G1 (100) | Q1 | ~1,200 | ≥95% accuracy, 33% token savings |
| T3 | D | G1 (100) | Q1 | ~1,120 | ≥95% accuracy, 38% token savings |
| T4 | A | G1 (100) | Q2 | ~1,800 | 100% round-trip fidelity |
| T5 | C2 | G1 (100) | Q2 | ~1,200 | 100% round-trip fidelity |
| T6 | D | G1 (100) | Q2 | ~1,120 | 100% round-trip fidelity |
| T7 | C2 | G2 (200) | Q1 | ~2,400 | Validate linear scaling |
| T8 | D | G2 (200) | Q1 | ~2,240 | Validate linear scaling |
| T9 | D | G2 (200) | Q3 | ~2,240 | Complex query on larger graph |

**Total tests:** 9 (3 formats × 3 graph/query combinations)

### **Metrics to Collect**

| Metric | Measurement | Target |
|--------|-------------|--------|
| **Input tokens** | Actual token count from LLM API | Match estimates ±10% |
| **Output tokens** | LLM response token count | ~200 |
| **Accuracy** | % correct nodes/edges identified | ≥95% |
| **Comprehension score** | Manual 1-5 rating | ≥4 |
| **Round-trip fidelity** | Graph unchanged after CRUD | 100% (Q2 tests) |

### **Expected Results**

**Hypothesis 1:** Format D achieves ~38% token savings with equal accuracy
**Hypothesis 2:** Format C2 achieves ~33% token savings with better round-trip fidelity than D
**Hypothesis 3:** Token costs scale linearly (200 nodes = 2× tokens of 100 nodes)

---

## Implementation Checklist

### **Phase 1: Test Data Generation** ⏭ NEXT

- [ ] Create synthetic 100-node graph (G1) with 40% nesting relationships
- [ ] Create synthetic 200-node graph (G2) with 40% nesting relationships
- [ ] Generate semantic IDs for all nodes
- [ ] Validate against ontology rules (all functions have REQs, MODs, etc.)
- [ ] Export as standard JSON (inter-app format)

**Estimated time:** 1.5 hours

### **Phase 2: Format Serialization**

- [ ] Implement `serialize_to_format_a.py` (baseline flat JSON)
- [ ] Implement `serialize_to_format_c2.py` (unified JSON)
- [ ] Implement `serialize_to_format_d.py` (GraphV3+ markdown)
- [ ] Validate outputs against specifications
- [ ] Manually verify token estimates with small sample

**Estimated time:** 2 hours

### **Phase 3: LLM Test Execution**

- [ ] Create query prompt templates (Q1, Q2, Q3)
- [ ] Execute 9 tests (see test matrix above)
- [ ] Capture token counts from LLM API response
- [ ] Record LLM responses for accuracy analysis

**Estimated time:** 1.5 hours

### **Phase 4: Analysis & Reporting**

- [ ] Calculate actual token savings vs baseline (Format A)
- [ ] Score comprehension manually (1-5 scale per test)
- [ ] Validate round-trip fidelity (T4, T5, T6)
- [ ] Check linear scaling hypothesis (G1 vs G2)
- [ ] Generate final recommendation with data

**Estimated time:** 1 hour

**Total estimated time:** ~6 hours

---

## Next Steps

### **Option 1: Proceed with Full Test (Option C)**
Execute all 4 phases, generate complete comparison report.

### **Option 2: Quick Validation**
Test only Format D vs C2 with single query to validate token estimates.

### **Option 3: Refine Specifications**
Review format specs, adjust before implementation.

---

## Key Design Decisions

### **1. Semantic IDs Eliminate Redundancy**
Format: `ValidateCreds.FN.001` encodes name, type, and uniqueness.
Benefit: No need for separate type prefix or redundant Type field.

### **2. Unified Edge Syntax (Format C2)**
Pattern: `[source, [target1, target2], type]` for 1:n relationships.
Benefit: Same syntax for all relationship types, ~40% token savings on nesting.

### **3. Markdown Efficiency (Format D)**
Approach: Direct semantic ID usage without JSON overhead.
Benefit: 38% token savings vs baseline, most human-readable.

### **4. Subgraph Strategy for Scale**
Approach: Caller extracts relevant context (module, use case, function).
Benefit: Linear scaling - 20% of nodes = 20% of tokens.

### **5. Three-Layer Architecture**
```
Neo4j ↔ Standard JSON (inter-app) ↔ Application ↔ Optimized Format (LLM)
```
Focus: Only optimize the expensive LLM communication layer.

**Ready to execute tests and validate hypotheses.**

---

## Repository Files

| File | Description |
|------|-------------|
| **[SUMMARY.md](SUMMARY.md)** | **This file** - Final test plan and format comparison |
| [CLAUDE.md](CLAUDE.md) | Project overview and ontology rules |
| [ontology_schema.json](ontology_schema.json) | Node/relationship types with 2-char codes (v1.2.0) |
| [format-c-improved.md](format-c-improved.md) | Format C2 detailed specification |
| [format-graphv3plus.md](format-graphv3plus.md) | Format D detailed specification |
| [format-f-simplified.md](format-f-simplified.md) | Subgraph strategy workflow |
| [requirements.md](requirements.md) | Original requirements and architecture |
| [test-matrix.md](test-matrix.md) | Extended test plan (reference) |

**Status:** Ready for test implementation - 9 tests across 3 formats and 2 graph sizes.
