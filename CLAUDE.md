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
2. **Format B: Minimal JSON** - Abbreviated keys, 2-char codes (~45-80 tokens/node)
3. **Format D: GraphV3+ Markdown** - Human-readable text format (~33-45 tokens/node)
4. **Format E: GraphV3+ Compact** - Ultra-efficient pipe-separated (~26-43 tokens/node)

**Note:** Format C (Hybrid JSON with nesting optimization) was removed after benchmarking showed it consistently underperformed Format B by 20-33% in token efficiency while adding structural complexity.

### Test Matrix Dimensions
- **Graph sizes**: 50, 100, 150 nodes
- **Name collision rates**: 0%, 15% (tests counter effectiveness)
- **Query types**: Dependency queries, impact analysis, data flow tracing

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

### Example Format E (Compact - Recommended)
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
- Best LLM performance (87.5% success rate, fastest response time)

## Python Development

This project follows Python best practices:
- Always use virtual environment (see global CLAUDE.md rules)
- Neo4j driver for graph queries
- Pandas for metrics aggregation

## Key Design Principles

1. **Schema-driven**: Use [ontology_schema.json](ontology_schema.json) as single source of truth
2. **Token efficiency**: Every format optimization is measured in tokens/node
3. **Readability matters**: Balance compactness with LLM/human comprehension
4. **Real-world testing**: Use actual Neo4j data, not mock data
5. **Systematic comparison**: Test multiple formats, sizes, and query types

## Documentation Files

- [uid.md](uid.md) - Detailed analysis of ID strategies and token costs
- [formateval.md](formateval.md) - Format evaluation test architecture and workflow
- [ontology_schema.json](ontology_schema.json) - Complete ontology definition (canonical reference)

## Important Constraints

- Names are PascalCase, max 25 chars (per ontology rules)
- All functions must satisfy ontology connectivity rules
- Flow relationships must form valid chains (Actor input → Functions → Actor output)
- External data structures must be defined via SCHEMA nodes
