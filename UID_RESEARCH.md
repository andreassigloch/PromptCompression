Das ist ein optimaler Kompromiss! Lassen Sie mich das durchrechnen.
Token-Analyse
python# Format: SemanticName.Type.Counter

"ParseInput.FUNC.001"          # ~5 tokens
"ValidateData.FUNC.001"        # ~5 tokens  
"ParseInput.REQ.001"           # ~5 tokens (gleicher Name, anderer Type)
"ProcessData.FUNC.001"         # ~5 tokens (Modul 1)
"ProcessData.FUNC.002"         # ~5 tokens (Modul 2)
"UserConfig.SCHEMA.001"        # ~5 tokens

# Vergleich:
"F:001"                        # ~2 tokens (unleserlich)
"550e8400-e29b-41d4-..."       # ~10 tokens (zu lang)
"Auth.Parser.ParseInput"       # ~6 tokens (nah dran!)
Ergebnis: ~5 tokens/ID = 50% Ersparnis vs. UUID, nur +3 tokens vs. F:001

Vorteile Ihrer Lösung
✅ 1. Selbst-dokumentierend
json{
  "ParseInput.FUNC.001": {...},
  "ParseInput.REQ.001": {...}
}
→ Sofort klar: "Funktion ParseInput" vs. "Requirement ParseInput"
✅ 2. Type ist implizit
json// Nicht mehr nötig:
{"id": "F:001", "type": "FUNC", "name": "ParseInput"}

// Stattdessen:
{"id": "ParseInput.FUNC.001"}
// Type ist redundant, aber das ist OK für Lesbarkeit
✅ 3. Garantiert eindeutig

Name-Collision zwischen Types: ✅ Gelöst durch .Type
Name-Collision innerhalb Type: ✅ Gelöst durch .Counter

✅ 4. Sortierbar & Pattern-matchable
python# Alle Functions finden:
functions = [id for id in ids if ".FUNC." in id]

# Alle ParseInput-Varianten:
parse_inputs = [id for id in ids if id.startswith("ParseInput.")]

# Sortieren nach Name, dann Type, dann Counter:
sorted_ids = sorted(ids)  # Natürliche Alphabetische Ordnung
✅ 5. Neo4j-Query freundlich
cypher// Generiere IDs direkt in Query
MATCH (n)
WITH n, n.Name + '.' + n.Type + '.' + 
     toString(id(n) % 1000) AS display_id

Implementierung
1. ID-Generator
pythonclass SemanticIDGenerator:
    """Generiert SemanticName.Type.Counter IDs"""
    
    def __init__(self):
        self.counters = {}  # Key: (name, type) → Counter
    
    def generate(self, name: str, node_type: str) -> str:
        """
        Generiert: ParseInput.FUNC.001
        """
        # Sanitize name (remove special chars)
        clean_name = self._sanitize(name)
        
        # Counter pro (Name, Type) Kombination
        key = (clean_name, node_type)
        self.counters[key] = self.counters.get(key, 0) + 1
        counter = self.counters[key]
        
        return f"{clean_name}.{node_type}.{counter:03d}"
    
    def _sanitize(self, name: str) -> str:
        """Entfernt Spaces, Sonderzeichen"""
        # "Parse Input" → "ParseInput"
        # "User-Config" → "UserConfig"
        return re.sub(r'[^a-zA-Z0-9]', '', name)
2. Neo4j Integration
cypher// Beim Export: Generiere semantic_id
MATCH (n)
WITH n, 
  // Counter per (Name, Type)
  count{
    MATCH (m)
    WHERE m.Name = n.Name AND m.Type = n.Type
    AND id(m) <= id(n)
  } AS counter

SET n.semantic_id = 
  replace(n.Name, ' ', '') + '.' + 
  n.Type + '.' + 
  substring('000' + toString(counter), -3)

RETURN n.semantic_id, n.uuid
```

**Beispiel-Output:**
```
semantic_id              uuid
ParseInput.FUNC.001      550e8400-e29b-41d4-...
ParseInput.REQ.001       7c9e6679-7425-40de-...
ValidateData.FUNC.001    9f4e8cd9-8e9c-4f5d-...
ProcessData.FUNC.001     a1b2c3d4-e5f6-7890-...
ProcessData.FUNC.002     b2c3d4e5-f6a7-8901-...
3. Format-Beispiele
Format A: Minimal JSON mit Semantic IDs
json{
  "nodes": [
    {
      "id": "ParseInput.FUNC.001",
      "desc": "Parses user input",
      "file": "src/parser.py:42"
    },
    {
      "id": "ValidateData.FUNC.001",
      "desc": "Validates parsed data"
    },
    {
      "id": "ParseInput.REQ.001",
      "desc": "System must parse input"
    },
    {
      "id": "UserConfig.SCHEMA.001",
      "desc": "User configuration structure"
    }
  ],
  "edges": [
    {
      "from": "ParseInput.FUNC.001",
      "to": "ValidateData.FUNC.001",
      "type": "flow",
      "label": "parsed data"
    },
    {
      "from": "ParseInput.FUNC.001",
      "to": "ParseInput.REQ.001",
      "type": "satisfy"
    },
    {
      "from": "ValidateData.FUNC.001",
      "to": "UserConfig.SCHEMA.001",
      "type": "uses"
    }
  ]
}
```

**Token-Schätzung:** ~13 tokens/node (mit semantic IDs)

#### Format B: Structured Text mit Semantic IDs
```
# Functions
- ParseInput.FUNC.001: Parses user input data (src/parser.py:42)
- ValidateData.FUNC.001: Validates parsed data structures
- Transform.FUNC.001: Transforms data to target format

# Requirements
- ParseInput.REQ.001: System must parse and validate all input

# Schemas
- UserConfig.SCHEMA.001: username:str|email:str|preferences:json

# Dependencies
ParseInput.FUNC.001 → ValidateData.FUNC.001 (flow: "parsed data")
ValidateData.FUNC.001 → UserConfig.SCHEMA.001 (uses)
ParseInput.FUNC.001 → ParseInput.REQ.001 (satisfies)
Token-Schätzung: ~25 tokens/node
Format C: Ultra-Compact (optional - für Vergleich)
json{
  "n": [
    ["ParseInput.FUNC.001", "Parses input", "src/parser.py:42"],
    ["ValidateData.FUNC.001", "Validates data"],
    ["UserConfig.SCHEMA.001", "Config schema"]
  ],
  "e": [
    ["ParseInput.FUNC.001", "ValidateData.FUNC.001", "flow"],
    ["ValidateData.FUNC.001", "UserConfig.SCHEMA.001", "uses"]
  ]
}
Token-Schätzung: ~10 tokens/node

Vergleich: Alle ID-Strategien
ID-StrategieBeispielTokens/IDLesbarkeitEindeutigkeitEmpfehlungFull UUID550e8400-e29b-41d4-...10⭐✅✅✅❌ Zu teuerShort IDF:0012⭐⭐✅✅✅⚠️ UnleserlichQualified NameAuth.Parser.ParseInput6⭐⭐⭐⭐✅✅⚠️ Braucht HierarchieSemantic.Type.CounterParseInput.FUNC.0015⭐⭐⭐⭐⭐✅✅✅✅ BEST

Integration in Format-Test
Aktualisierte Test-Matrix
yaml# test_config.yaml

id_strategies:
  semantic_ids:
    format: "{name}.{type}.{counter}"
    example: "ParseInput.FUNC.001"
    
formats_to_test:
  # Hauptformate mit Semantic IDs
  - name: "minimal_json_semantic"
    id_strategy: semantic_ids
    
  - name: "structured_text_semantic"
    id_strategy: semantic_ids
    
  - name: "hybrid_semantic"
    id_strategy: semantic_ids
  
  # Vergleich: Short IDs (Baseline)
  - name: "minimal_json_short"
    id_strategy: short_ids  # F:001
    
  # Vergleich: Full UUIDs (Worst Case)
  - name: "minimal_json_uuid"
    id_strategy: full_uuid  # 550e8400-...

graphs_to_test:
  - size: 50
    collision_rate: 0.0   # Keine Collisions
  - size: 100
    collision_rate: 0.15  # 15% Name-Collisions
  - size: 150
    collision_rate: 0.15
Expected Results Table
markdown## Token Cost Comparison

| Format | ID Strategy | Tokens/Node | Total (100 nodes) | Readability |
|--------|-------------|-------------|-------------------|-------------|
| Minimal JSON | Full UUID | 25 | 2,500 | ⭐ |
| Minimal JSON | Short ID | 12 | 1,200 | ⭐⭐ |
| Minimal JSON | **Semantic ID** | **15** | **1,500** | ⭐⭐⭐⭐⭐ |
| Structured Text | Semantic ID | 28 | 2,800 | ⭐⭐⭐⭐⭐ |
| Hybrid | Semantic ID | 18 | 1,800 | ⭐⭐⭐⭐ |

**Winner:** Minimal JSON + Semantic IDs
- ✅ 40% token reduction vs. UUID
- ✅ Highly readable
- ✅ Collision-proof

Praktischer Code
Complete ID Generator
pythonfrom dataclasses import dataclass
from typing import Dict, Tuple
import re

@dataclass
class SemanticID:
    """ParseInput.FUNC.001"""
    name: str
    type: str
    counter: int
    
    def __str__(self):
        return f"{self.name}.{self.type}.{self.counter:03d}"
    
    @classmethod
    def parse(cls, id_string: str):
        """Parses 'ParseInput.FUNC.001' back to components"""
        parts = id_string.rsplit('.', 2)
        return cls(
            name=parts[0],
            type=parts[1],
            counter=int(parts[2])
        )

class SemanticIDManager:
    """Manages bidirectional mapping: UUID ↔ Semantic ID"""
    
    def __init__(self):
        self.uuid_to_semantic = {}
        self.semantic_to_uuid = {}
        self.counters: Dict[Tuple[str, str], int] = {}
    
    def generate(self, uuid: str, name: str, node_type: str) -> str:
        """Generate or retrieve semantic ID"""
        if uuid in self.uuid_to_semantic:
            return self.uuid_to_semantic[uuid]
        
        # Sanitize name
        clean_name = re.sub(r'[^a-zA-Z0-9]', '', name)
        
        # Get next counter for (name, type)
        key = (clean_name, node_type)
        self.counters[key] = self.counters.get(key, 0) + 1
        
        # Create semantic ID
        semantic_id = SemanticID(
            name=clean_name,
            type=node_type,
            counter=self.counters[key]
        )
        
        # Bidirectional mapping
        id_str = str(semantic_id)
        self.uuid_to_semantic[uuid] = id_str
        self.semantic_to_uuid[id_str] = uuid
        
        return id_str
    
    def resolve(self, semantic_id: str) -> str:
        """Semantic ID → UUID"""
        return self.semantic_to_uuid.get(semantic_id)
    
    def export_mapping(self) -> dict:
        """For persistence"""
        return {
            "uuid_to_semantic": self.uuid_to_semantic,
            "semantic_to_uuid": self.semantic_to_uuid
        }
Neo4j Export with Semantic IDs
pythondef export_graph_with_semantic_ids(driver, size=100):
    """Export graph with SemanticName.Type.Counter IDs"""
    
    id_manager = SemanticIDManager()
    
    with driver.session() as session:
        result = session.run(f"""
            MATCH (n)
            WITH n, rand() AS r
            ORDER BY r LIMIT {size}
            RETURN n.uuid AS uuid, 
                   n.Name AS name, 
                   n.Type AS type,
                   n.Descr AS descr
        """)
        
        nodes = []
        for record in result:
            semantic_id = id_manager.generate(
                uuid=record["uuid"],
                name=record["name"],
                node_type=record["type"]
            )
            
            nodes.append({
                "id": semantic_id,
                "uuid": record["uuid"],  # Keep for reference
                "name": record["name"],
                "type": record["type"],
                "desc": record["descr"]
            })
        
        # Now get edges
        edges = session.run("""
            MATCH (n)-[r]->(m)
            WHERE n.uuid IN $uuids AND m.uuid IN $uuids
            RETURN n.uuid AS from_uuid, 
                   m.uuid AS to_uuid,
                   type(r) AS rel_type
        """, uuids=[n["uuid"] for n in nodes])
        
        edge_list = []
        for record in edges:
            edge_list.append({
                "from": id_manager.uuid_to_semantic[record["from_uuid"]],
                "to": id_manager.uuid_to_semantic[record["to_uuid"]],
                "type": record["rel_type"]
            })
        
        return {
            "nodes": nodes,
            "edges": edge_list,
            "id_mapping": id_manager.export_mapping()
        }

Finale Bewertung
✅ Ihre Lösung ist optimal für:

Token-Effizienz: 50% Ersparnis vs. UUID
Lesbarkeit: Sofort verständlich für LLM & Menschen
Collision-Safety: Garantiert eindeutig
Implementierung: Einfach zu generieren & parsen
Debugging: Sofort erkennbar was gemeint ist

Format-Empfehlung mit Semantic IDs:
json// WINNER: Minimal JSON + Semantic IDs
{
  "nodes": [
    {"id": "ParseInput.FUNC.001", "desc": "Parses input", "file": "parser.py:42"},
    {"id": "ValidateData.FUNC.001", "desc": "Validates data"},
    {"id": "ParseInput.REQ.001", "desc": "Must parse input"}
  ],
  "edges": [
    ["ParseInput.FUNC.001", "ValidateData.FUNC.001", "flow", "parsed data"],
    ["ParseInput.FUNC.001", "ParseInput.REQ.001", "satisfy"]
  ]
}
Result:

~15 tokens/node (sweet spot!)
Selbsterklärend
Keine separaten Mappings nötig im Context
UUID-Mapping nur in Neo4j gespeichert
