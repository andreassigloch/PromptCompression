4. Gescriptete Claude Code Test-Architektur
4.1 Workflow
bash# Schritt 1: Test-Daten generieren
python generate_test_graphs.py --sizes 50,100,150

# Schritt 2: Alle Formate serialisieren
python serialize_formats.py --graph data/graph_100.json --all-formats

# Schritt 3: Claude Code batch-testen
./run_claude_code_tests.sh

# Schritt 4: Metriken aggregieren
python analyze_results.py --output report.md
```

### 4.2 File-Struktur
```
format-comparison/
├── data/
│   ├── graph_50.json          # Neo4j Export (50 Nodes)
│   ├── graph_100.json          # Neo4j Export (100 Nodes)
│   └── graph_150.json          # Neo4j Export (150 Nodes)
│
├── formats/
│   ├── minimal_json/
│   │   ├── graph_50.txt
│   │   ├── graph_100.txt
│   │   └── graph_150.txt
│   ├── structured_text/
│   ├── natural_language/
│   ├── hybrid/
│   └── ultra_compact/
│
├── prompts/
│   ├── dependency_query.txt    # "List all functions that X depends on"
│   ├── impact_query.txt        # "What is affected if X changes?"
│   └── flow_query.txt          # "Describe data flow from X to Y"
│
├── results/
│   ├── minimal_json_50.json    # {"tokens_in": 623, "tokens_out": 45, ...}
│   ├── minimal_json_100.json
│   └── ... (5 formats × 3 sizes × 3 queries = 45 files)
│
├── scripts/
│   ├── generate_test_graphs.py
│   ├── serialize_formats.py
│   ├── run_claude_code_tests.sh
│   └── analyze_results.py
│
└── report.md                   # Final comparison report
4.3 Claude Code Scripting
bash#!/bin/bash
# run_claude_code_tests.sh

FORMATS=("minimal_json" "structured_text" "natural_language" "hybrid" "ultra_compact")
SIZES=(50 100 150)
QUERIES=("dependency_query" "impact_query" "flow_query")

for format in "${FORMATS[@]}"; do
  for size in "${SIZES[@]}"; do
    for query in "${QUERIES[@]}"; do
      
      # Kontext-Datei + Query kombinieren
      CONTEXT="formats/${format}/graph_${size}.txt"
      PROMPT=$(cat prompts/${query}.txt)
      
      # Claude Code ausführen (one-shot)
      echo "Testing: ${format} / ${size} nodes / ${query}"
      
      # Via stdin oder temp file
      cat "$CONTEXT" > /tmp/context.txt
      echo -e "\n\n${PROMPT}" >> /tmp/context.txt
      
      # Claude Code call + Output capture
      claude --json < /tmp/context.txt > results/${format}_${size}_${query}.json 2>&1
      
      # Token-Count aus Response extrahieren
      # (Claude Code liefert usage-Statistik)
      
    done
  done
done

echo "✅ All tests completed. Run analyze_results.py for report."
4.4 Vereinfachte Python Scripts
generate_test_graphs.py:
python"""
Exportiert Neo4j Subgraphen verschiedener Größen.
Generiert Short-ID-Mappings.
"""

from neo4j import GraphDatabase
import json

def export_subgraph(driver, size: int):
    with driver.session() as session:
        # Random sample von Nodes
        result = session.run(f"""
            MATCH (n)
            WITH n, rand() as r
            ORDER BY r
            LIMIT {size}
            MATCH (n)-[r]->(m)
            RETURN n, r, m
        """)
        
        # Graph aufbauen + Short IDs generieren
        graph = build_graph_with_short_ids(result)
        
        with open(f"data/graph_{size}.json", "w") as f:
            json.dump(graph, f, indent=2)

# Short ID Generator
def generate_short_id(node_type: str, counter: int) -> str:
    """F:001, S:abc, U:xy1, etc."""
    prefix = node_type[0]  # F, S, U, etc.
    if counter < 1000:
        suffix = f"{counter:03d}"  # 001, 002, ...
    else:
        suffix = base62_encode(counter)  # abc, xyz, ...
    return f"{prefix}:{suffix}"
serialize_formats.py:
python"""
Konvertiert graph.json in alle 5 Formate.
"""

import json
from pathlib import Path

class FormatSerializer:
    @staticmethod
    def minimal_json(graph):
        """Format A"""
        return json.dumps({
            "n": [{"i": n["short_id"], "t": n["type"], "n": n["name"]} 
                  for n in graph["nodes"]],
            "e": [{"f": e["from"], "t": e["to"], "r": e["type"]} 
                  for e in graph["edges"]]
        }, separators=(',', ':'))  # No whitespace
    
    @staticmethod
    def structured_text(graph):
        """Format B"""
        output = []
        
        # Group by type
        by_type = {}
        for node in graph["nodes"]:
            by_type.setdefault(node["type"], []).append(node)
        
        for node_type, nodes in by_type.items():
            output.append(f"\n# {node_type}s")
            for n in nodes:
                output.append(f"- {n['name']} [{n['short_id']}]: {n['desc']}")
        
        output.append("\n# Dependencies")
        for e in graph["edges"]:
            output.append(f"{e['from']} → {e['to']} ({e['type']})")
        
        return "\n".join(output)
    
    # ... weitere Formate

def main():
    for size in [50, 100, 150]:
        graph = json.load(open(f"data/graph_{size}.json"))
        
        for format_name in ["minimal_json", "structured_text", ...]:
            serializer = getattr(FormatSerializer, format_name)
            output = serializer(graph)
            
            Path(f"formats/{format_name}").mkdir(exist_ok=True)
            with open(f"formats/{format_name}/graph_{size}.txt", "w") as f:
                f.write(output)
analyze_results.py:
python"""
Aggregiert alle Test-Results und generiert Report.
"""

import json
from pathlib import Path
import pandas as pd

def parse_claude_output(file_path):
    """Extract metrics from Claude Code JSON output"""
    data = json.load(open(file_path))
    return {
        "tokens_in": data["usage"]["input_tokens"],
        "tokens_out": data["usage"]["output_tokens"],
        "response_text": data["content"][0]["text"],
        # Quality-Scoring (manual oder LLM-based)
    }

def main():
    results = []
    
    for result_file in Path("results").glob("*.json"):
        # Parse filename: minimal_json_50_dependency_query.json
        parts = result_file.stem.split("_")
        format_name = "_".join(parts[:-3])
        size = int(parts[-2])
        query = parts[-1]
        
        metrics = parse_claude_output(result_file)
        
        results.append({
            "format": format_name,
            "size": size,
            "query": query,
            **metrics
        })
    
    df = pd.DataFrame(results)
    
    # Aggregation
    summary = df.groupby("format").agg({
        "tokens_in": ["mean", "std"],
        "tokens_out": ["mean", "std"],
    })
    
    # Generate Markdown Report
    generate_markdown_report(df, summary)

5. Minimal Test-Setup
5.1 Quick-Start (1 Tag)
bash# 1. Neo4j Graph vorbereiten (100 Nodes)
python -c "
from neo4j import GraphDatabase
# ... Export 100-Node-Subgraph
"

# 2. Short IDs generieren
python generate_short_ids.py

# 3. 3 Formate testen (Minimal, Structured, Hybrid)
python serialize_formats.py --formats minimal_json,structured_text,hybrid

# 4. 1 Query pro Format
for format in minimal_json structured_text hybrid; do
  claude < formats/$format/graph_100.txt --json > results/${format}_100.json
done

# 5. Quick-Vergleich
python -c "
import json
for f in ['minimal_json', 'structured_text', 'hybrid']:
    data = json.load(open(f'results/{f}_100.json'))
    print(f'{f}: {data[\"usage\"][\"input_tokens\"]} tokens')
"
```

**Output:**
```
minimal_json: 1,234 tokens
structured_text: 2,567 tokens
hybrid: 1,456 tokens
