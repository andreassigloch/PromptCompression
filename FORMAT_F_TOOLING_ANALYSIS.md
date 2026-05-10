# Format F Tooling Analysis: Python Validation & Executability

**Date:** 2025-10-28
**Author:** andreas@siglochconsulting

## Objective

Evaluate whether Format F (Python+Markdown pseudo-code) can leverage Python's ecosystem for:
1. **Syntax validation** (compile checks)
2. **AST parsing** (structural analysis)
3. **Linting** (ruff, pylint, mypy)
4. **Type checking** (mypy)
5. **Executability** (running as actual Python)

---

## Current Format F Syntax

### Example (G0 Graph)
```python
# === Systems Engineering Graph ===

## Nodes

### Systems (SYS)
UrbanMobilityVehicle = "SY:UrbanMobilityVehicle.002"  # Description

### Functions (FUNC)
DashReceiveInput = "FN:DashReceiveInput.002"  # Processes commands
DashDisplayInfo = "FN:DashDisplayInfo.002"  # Presents info

## Relationships

### Flow (flow)
UrbanDriver >> DashReceiveInput: "User commands"
DashReceiveInput >> DashDisplayInfo: "Display request"

### Satisfy (satisfy)
DashDisplayInfo -> SystemAnalysis
```

---

## Test Results: Python Tooling Compatibility

### 1. ✗ Python Compilation (`py_compile`)

**Command:**
```bash
python3 -m py_compile format_F_G0.txt
```

**Result:**
```
SyntaxError: illegal target for annotation
Line 54: UrbanDriver >> WeathrRegulateClimate: "Comfort settings"
```

**Issue:** The `>>` operator with `:` syntax is not valid Python.

**Explanation:**
- `A >> B: "text"` looks like a type annotation but isn't valid
- Python expects `>>` as bitwise right shift, not a flow operator
- Markdown headers (`## Nodes`) are treated as comments but don't break parsing
- Naked variable assignments work fine (`UrbanDriver = "AC:..."`)

---

### 2. ✗ AST Parsing (`ast.parse`)

**Test Code:**
```python
import ast
with open('format_F_G0.txt', 'r') as f:
    tree = ast.parse(f.read())
```

**Result:**
```
SyntaxError: illegal target for annotation
Line 54: UrbanDriver >> WeathrRegulateClimate: "Comfort settings"
```

**Issue:** Same as compilation - `>>` operator breaks Python AST.

**What Works:**
- Node declarations: `UrbanDriver = "AC:UrbanDriver.001"` ✓
- Comments: `# Description` ✓
- Markdown headers treated as comments ✓

**What Breaks:**
- Flow operators: `A >> B: "description"` ✗
- Satisfy operators: `A -> B` ✗ (actually valid, but context-dependent)
- Allocate operators: `Module << [Func1, Func2]` ✗

---

### 3. ✗ Linting (ruff, pylint)

**Not Tested** - Would fail at parsing stage before linting rules apply.

---

### 4. ✗ Type Checking (mypy)

**Not Tested** - Would fail at parsing stage before type analysis.

---

### 5. ✗ Executability

**Current Format:** Not executable as Python due to syntax errors.

---

## Why Format F Breaks Python Tooling

### Problematic Constructs

1. **`A >> B: "description"`**
   - `>>` is Python's right-shift operator
   - Can't be used with `:` annotation syntax
   - Not overloadable in this context

2. **`A -> B`**
   - `->` is Python's function annotation operator
   - Only valid in function signatures: `def foo() -> int:`
   - Can't be used as standalone statement

3. **`Module << [Func1, Func2]`**
   - `<<` is Python's left-shift operator
   - Can't assign to it directly

4. **Markdown headers (`## Nodes`)**
   - Treated as comments (fine)
   - But not standard docstring format

---

## Solutions: Making Format F Python-Compatible

### Option 1: Valid Python Syntax (Executable Format F)

**Redesign using Python-native constructs:**

```python
"""Systems Engineering Graph"""

# === Node Definitions ===

class Graph:
    # Systems
    UrbanMobilityVehicle = "SY:UrbanMobilityVehicle.002"

    # Functions
    DashReceiveInput = "FN:DashReceiveInput.002"
    DashDisplayInfo = "FN:DashDisplayInfo.002"

    # === Relationships ===

    @staticmethod
    def flows():
        """Flow relationships"""
        return [
            ("UrbanDriver", "DashReceiveInput", "User commands"),
            ("DashReceiveInput", "DashDisplayInfo", "Display request"),
        ]

    @staticmethod
    def satisfies():
        """Satisfy relationships"""
        return [
            ("DashDisplayInfo", "SystemAnalysis"),
        ]
```

**Pros:**
- ✅ Valid Python (compiles, AST parseable)
- ✅ Executable
- ✅ Lintable, type-checkable
- ✅ IDE support (autocomplete, navigation)
- ✅ Can import and use: `from graph import Graph; Graph.flows()`

**Cons:**
- ❌ More verbose (+30-50% tokens)
- ❌ Less readable than Format F
- ❌ Loses operator syntax benefits

**Token estimate:** ~4,000-5,000 tokens (vs 2,500 for current Format F)

---

### Option 2: Custom DSL with Python Parser

**Keep Format F syntax, add custom parser:**

```python
# format_f_parser.py
import re
from typing import List, Tuple

def parse_format_f(content: str) -> dict:
    """Parse Format F pseudo-code into structured data."""
    graph = {"nodes": [], "relationships": []}

    # Parse node declarations: VarName = "TYPE:Name.001"
    node_pattern = r'^(\w+)\s*=\s*"([A-Z]{2}):([^"]+)"'
    for match in re.finditer(node_pattern, content, re.MULTILINE):
        var_name, type_code, full_id = match.groups()
        graph["nodes"].append({
            "var": var_name,
            "type": type_code,
            "id": full_id
        })

    # Parse flow relationships: A >> B: "description"
    flow_pattern = r'^(\w+)\s*>>\s*(\w+):\s*"([^"]+)"'
    for match in re.finditer(flow_pattern, content, re.MULTILINE):
        source, target, desc = match.groups()
        graph["relationships"].append({
            "type": "flow",
            "source": source,
            "target": target,
            "desc": desc
        })

    # Parse satisfy relationships: A -> B
    satisfy_pattern = r'^(\w+)\s*->\s*(\w+)'
    for match in re.finditer(satisfy_pattern, content, re.MULTILINE):
        source, target = match.groups()
        graph["relationships"].append({
            "type": "satisfy",
            "source": source,
            "target": target
        })

    return graph
```

**Usage:**
```bash
# Validate Format F syntax
python3 format_f_parser.py validate format_F_G0.txt

# Convert to JSON
python3 format_f_parser.py convert format_F_G0.txt > graph.json

# Lint check
python3 format_f_parser.py lint format_F_G0.txt
```

**Pros:**
- ✅ Keep Format F syntax (readable, efficient)
- ✅ Custom validation rules
- ✅ Can enforce ontology rules
- ✅ Flexible (add custom checks)

**Cons:**
- ❌ No Python tooling reuse (custom parser)
- ❌ Need to maintain parser
- ❌ No IDE support without custom LSP

**Effort:** ~200-300 lines of parser code

---

### Option 3: Hybrid - Python Core + DSL Extensions

**Make most of Format F valid Python, keep operators as strings:**

```python
"""Systems Engineering Graph"""

# === Nodes ===

class Nodes:
    # Systems
    UrbanMobilityVehicle = "SY:UrbanMobilityVehicle.002"

    # Functions
    DashReceiveInput = "FN:DashReceiveInput.002"
    DashDisplayInfo = "FN:DashDisplayInfo.002"

# === Relationships ===

FLOWS = """
UrbanDriver >> DashReceiveInput: "User commands"
DashReceiveInput >> DashDisplayInfo: "Display request"
"""

SATISFIES = """
DashDisplayInfo -> SystemAnalysis
"""

# Parse relationships at runtime
import format_f_parser
flows = format_f_parser.parse_flows(FLOWS)
satisfies = format_f_parser.parse_satisfies(SATISFIES)
```

**Pros:**
- ✅ Node declarations valid Python (lintable, type-checkable)
- ✅ Relationships as strings (preserves operator syntax)
- ✅ Partially executable
- ✅ Can use Python tools on node sections

**Cons:**
- ❌ Relationships not validated by Python
- ❌ Mixed paradigm (some Python, some DSL)
- ❌ More complex parsing

**Token estimate:** ~3,200-3,800 tokens (between current F and full Python)

---

### Option 4: Python Operator Overloading (Executable DSL)

**Make operators work via Python magic methods:**

```python
"""Systems Engineering Graph - Executable Format F"""

class Node:
    def __init__(self, id: str, desc: str = ""):
        self.id = id
        self.desc = desc
        self.relationships = []

    def __rshift__(self, other):
        """Overload >> for flow"""
        return FlowRelationship(self, other)

    def __sub__(self, other):
        """Overload -> for satisfy (using -)"""
        return SatisfyRelationship(self, other)

    def __lshift__(self, others):
        """Overload << for allocate"""
        return AllocateRelationship(self, others)

class FlowRelationship:
    def __init__(self, source: Node, target: Node):
        self.source = source
        self.target = target
        self.desc = ""

    def __call__(self, desc: str):
        """Allow: A >> B: "desc" as (A >> B)("desc")"""
        self.desc = desc
        return self

# Usage (valid Python!):
UrbanDriver = Node("AC:UrbanDriver.002", "Urban driver")
DashReceiveInput = Node("FN:DashReceiveInput.002", "Processes commands")

# This is valid Python!
flow1 = UrbanDriver >> DashReceiveInput
flow1.desc = "User commands"

# Or with a workaround:
(UrbanDriver >> DashReceiveInput)("User commands")
```

**Pros:**
- ✅ Executable Python
- ✅ Uses operator syntax
- ✅ Lintable, type-checkable
- ✅ Can run validation at execution time

**Cons:**
- ❌ Can't use `:` syntax (not overloadable)
- ❌ Need workaround: `(A >> B)("desc")` instead of `A >> B: "desc"`
- ❌ More complex boilerplate
- ❌ Higher token count

**Token estimate:** ~3,500-4,200 tokens

---

## Python Built-in Tooling Evaluation

### What Can We Use?

| Tool | Works on Format F? | Alternative |
|------|-------------------|-------------|
| **`py_compile`** | ✗ (syntax error) | Custom parser |
| **AST (`ast.parse`)** | ✗ (syntax error) | Regex-based parser |
| **Linting (ruff)** | ✗ (can't parse) | Custom linter |
| **Type checking (mypy)** | ✗ (can't parse) | Custom validator |
| **Syntax highlighting** | ✅ (Markdown + Python) | Works in VS Code |
| **Docstrings** | ✗ (not standard) | Custom extraction |
| **Import/Execute** | ✗ (not valid Python) | Option 4 (overloading) |

### What Actually Works?

1. ✅ **Syntax Highlighting:** VS Code treats it as Python + Markdown
2. ✅ **Git Diffs:** Readable line-by-line changes
3. ✅ **Grep/Search:** Easy to find patterns (`grep ">> "`)
4. ❌ **Python Compilation:** Breaks on operators
5. ❌ **AST Parsing:** Can't build syntax tree
6. ❌ **IDE Autocomplete:** No type inference
7. ❌ **Static Analysis:** Can't analyze without parsing

---

## Recommendation

### Current Status: Format F is NOT Python-Compatible

**Reason:** The `>>`, `->`, `<<` operators in relationship declarations are not valid Python syntax.

**Impact:**
- ❌ Can't use `py_compile` for validation
- ❌ Can't use AST for structural analysis
- ❌ Can't use mypy for type checking
- ❌ Can't use ruff/pylint for linting
- ❌ Can't execute as Python

### Three Paths Forward

#### Path 1: Keep Current Format F (Recommended)

**Rationale:**
- Format F already achieves 100% LLM success rate
- Token efficiency competitive with Format E
- Readability superior to alternatives
- Custom parser is simple (~200 lines)

**Accept Trade-offs:**
- Build custom parser (already needed for Neo4j conversion anyway)
- No Python tooling reuse (but gain specialized validation)
- Custom linting rules for ontology compliance

**Action Items:**
1. Create `format_f_validator.py` (custom parser + ontology validator)
2. Add pre-commit hook for Format F validation
3. Document that Format F is pseudo-code, not executable Python

**Effort:** ~2-3 hours (parser + validator)

---

#### Path 2: Make Format F Python-Compatible (Executable)

**Use Option 4 (Operator Overloading):**

```python
# Executable Format F (valid Python)
from format_f_runtime import Node, Flow

UrbanDriver = Node("AC:UrbanDriver.002")
DashReceiveInput = Node("FN:DashReceiveInput.002")

# Valid Python with operator overloading
Flow(UrbanDriver, DashReceiveInput, "User commands")
# Or: (UrbanDriver >> DashReceiveInput)("User commands")
```

**Benefits:**
- ✅ Python tooling works (mypy, ruff, AST)
- ✅ Executable (can run validation in Python)
- ✅ IDE support (autocomplete, type hints)

**Trade-offs:**
- ❌ Syntax less elegant: `Flow(A, B, "desc")` vs `A >> B: "desc"`
- ❌ Higher token count (+20-30%)
- ❌ Boilerplate classes needed

**Effort:** ~4-6 hours (Node class, overloading, tests)

---

#### Path 3: Hybrid Approach (Best of Both Worlds)

**Node declarations in valid Python, relationships as DSL:**

```python
"""Graph Definition"""

# Valid Python - lintable, type-checkable
class Nodes:
    UrbanDriver = "AC:UrbanDriver.002"
    DashReceiveInput = "FN:DashReceiveInput.002"

# DSL syntax for relationships (parsed separately)
"""
## Relationships
UrbanDriver >> DashReceiveInput: "User commands"
DashDisplayInfo -> SystemAnalysis
"""
```

**Benefits:**
- ✅ Nodes validated by Python tools
- ✅ Relationships keep readable syntax
- ✅ Partial Python tooling reuse

**Trade-offs:**
- ❌ Mixed paradigm (complex)
- ❌ Still need custom parser for relationships

**Effort:** ~3-4 hours

---

## Proposed Solution: Custom Validator (Path 1)

Since Format F is optimized for **LLM comprehension** and **human readability**, not Python execution, I recommend:

### Build `format_f_validator.py`

```python
#!/usr/bin/env python3
"""
Format F Validator

Validates Format F pseudo-code against:
1. Syntax rules (node/relationship patterns)
2. Ontology rules (from ontology_schema.json)
3. Semantic consistency (referenced nodes exist)
"""

import re
import json
from typing import Dict, List, Set

class FormatFValidator:
    def __init__(self, ontology_path: str = "ontology_schema.json"):
        with open(ontology_path) as f:
            self.ontology = json.load(f)
        self.nodes = {}
        self.relationships = []
        self.errors = []

    def validate_file(self, filepath: str) -> bool:
        """Validate Format F file."""
        with open(filepath) as f:
            content = f.read()

        # 1. Parse nodes
        self._parse_nodes(content)

        # 2. Parse relationships
        self._parse_relationships(content)

        # 3. Check ontology rules
        self._validate_ontology()

        # 4. Check semantic consistency
        self._validate_references()

        return len(self.errors) == 0

    def _parse_nodes(self, content: str):
        """Extract node declarations."""
        pattern = r'^(\w+)\s*=\s*"([A-Z]{2}):([^"]+)"'
        for match in re.finditer(pattern, content, re.MULTILINE):
            var_name, type_code, full_id = match.groups()
            self.nodes[var_name] = {"type": type_code, "id": full_id}

    def _parse_relationships(self, content: str):
        """Extract relationships."""
        # Flow: A >> B: "desc"
        flow_pattern = r'^(\w+)\s*>>\s*(\w+):\s*"([^"]+)"'
        for match in re.finditer(flow_pattern, content, re.MULTILINE):
            source, target, desc = match.groups()
            self.relationships.append({
                "type": "flow",
                "source": source,
                "target": target,
                "desc": desc
            })

        # Satisfy: A -> B
        satisfy_pattern = r'^(\w+)\s*->\s*(\w+)$'
        for match in re.finditer(satisfy_pattern, content, re.MULTILINE):
            source, target = match.groups()
            self.relationships.append({
                "type": "satisfy",
                "source": source,
                "target": target
            })

    def _validate_ontology(self):
        """Check ontology rules."""
        # Example: Functions must have requirements
        for var, node in self.nodes.items():
            if node["type"] == "FN":
                has_req = any(
                    r["type"] == "satisfy" and r["source"] == var
                    for r in self.relationships
                )
                if not has_req:
                    self.errors.append(f"Function {var} missing requirement")

    def _validate_references(self):
        """Check all referenced nodes exist."""
        for rel in self.relationships:
            if rel["source"] not in self.nodes:
                self.errors.append(f"Unknown node: {rel['source']}")
            if rel["target"] not in self.nodes:
                self.errors.append(f"Unknown node: {rel['target']}")

    def print_report(self):
        """Print validation report."""
        print(f"Nodes: {len(self.nodes)}")
        print(f"Relationships: {len(self.relationships)}")

        if self.errors:
            print(f"\n✗ {len(self.errors)} errors found:")
            for error in self.errors:
                print(f"  - {error}")
            return False
        else:
            print("\n✓ Validation passed")
            return True

if __name__ == "__main__":
    import sys
    validator = FormatFValidator()
    success = validator.validate_file(sys.argv[1])
    validator.print_report()
    sys.exit(0 if success else 1)
```

**Usage:**
```bash
# Validate Format F file
python3 format_f_validator.py benchmark/results/serialized/format_F_G0.txt

# Add to pre-commit hook
python3 format_f_validator.py *.format_f.txt || exit 1
```

---

## Conclusion

**Format F is pseudo-code, not executable Python** - and that's okay!

**Why Not Make It Valid Python?**
1. Would sacrifice readability (goal #1)
2. Would increase token count (+20-30%)
3. LLMs already comprehend it perfectly (100% success rate)
4. Custom validator is simpler than Python boilerplate

**What We Gain with Custom Tooling:**
- ✅ Ontology-specific validation
- ✅ Semantic consistency checks
- ✅ Simple regex-based parsing
- ✅ Fast validation (<1ms)
- ✅ Custom error messages

**Recommendation:** Build `format_f_validator.py` (Path 1) rather than forcing Python compatibility.

---

**Next Steps:**
1. Implement `format_f_validator.py` (~200 lines)
2. Add validation to CI/CD pipeline
3. Document that Format F is pseudo-code
4. Consider LSP extension for IDE support (future work)

**Status:** Format F optimized for LLM/human readability, not Python execution - this is the correct trade-off.
