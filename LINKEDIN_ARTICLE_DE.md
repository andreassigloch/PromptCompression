# Wie wir komplexe Spezifikationen 3× effizienter mit KI bearbeiten

**Von Andreas Sigloch | Systems Engineering & AI Optimization**

---

## Das Problem: Zu viel Information, zu wenig Platz

Stellen Sie sich vor, Sie entwickeln ein Fahrzeug mit 200 Komponenten, Funktionen und Abhängigkeiten. Sie möchten eine KI nutzen, um die **technische Spezifikation zu erstellen und zu bearbeiten**.

**Die Herausforderung:** KI-Systeme haben ein begrenztes "Gedächtnis" – das sogenannte **Kontextfenster**.

Wie bei einem Gespräch, wo man sich nur an die letzten 10 Minuten erinnert:
- Zu viel Information? Die KI "vergisst" wichtige Details
- Spezifikation passt nicht ins Fenster? Keine Bearbeitung möglich
- Fragmentierte Informationen? Fehlerhafte Ergebnisse

**Unser Ziel:** Die gesamte Spezifikation so kompakt darstellen, dass die KI sie **vollständig erfassen und präzise bearbeiten** kann.

---

## Der Ansatz: Kompression ohne Informationsverlust

Wir haben fünf Darstellungsformate entwickelt und getestet:

**Format A – Klassisch (Volltext):**
```
"Funktion": {
  "ID": "NavigationBerechnung.FUNKTION.001",
  "Name": "NavigationBerechnung",
  "Beschreibung": "Berechnet optimale Route...",
  ...
}
```
→ 2.800 Token für 200 Komponenten

**Format E – Kompakt (unsere Innovation):**
```
FN:NavigationBerechnung.001
FN:NavigationBerechnung.001 -fl-> FN:RouteAnzeigen.001 (Routenplan)
```
→ 900 Token für dieselben 200 Komponenten

**Faktor 3× effizienter** – die gleiche Information in einem Drittel des Platzes.

---

## Der Test: Kann die KI damit arbeiten?

Wir haben **12 typische Entwicklungsaufgaben** getestet:

### Einfache Aufgaben:
- "Welche Funktionen hängen von der Navigation ab?"
- "Zeige den Datenfluss zwischen Komponenten"
- "Liste alle Anforderungen für Modul X"

### Komplexe Aufgaben:
- "Benenne Funktion X um und aktualisiere alle Abhängigkeiten"
- "Füge eine neue Komponente hinzu und prüfe Konsistenz"
- "Validiere das System gegen alle 15 Ontologie-Regeln"

**Über 480 Tests** mit drei KI-Modellen (Claude Haiku, Sonnet, Open Source)

---

## Die Ergebnisse: Kompakt schlägt Volltext

### Erfolgsrate (kann die KI die Aufgabe lösen?)

| Format | Einfache Aufgaben | Komplexe Aufgaben | Gesamt |
|--------|------------------|-------------------|---------|
| **A (Volltext)** | 100% | 50% | **79%** |
| **E (Kompakt)** | 100% | 100% | **100%** |

**Überraschung:** Das kompakte Format funktioniert **besser**!

### Kontextfenster-Nutzung

| Format | Tokens | Max. Spezifikationsgröße |
|--------|--------|--------------------------|
| Volltext | 2.800 | ~70 Komponenten |
| **Kompakt** | **900** | **~220 Komponenten** |

**3× mehr Spezifikation** passt ins gleiche Kontextfenster.

### Antwortqualität

- **Präzision:** +21% (weniger Fehler)
- **Geschwindigkeit:** -30% (schnellere Antworten)
- **Konsistenz:** 100% (statt 79%)

---

## Warum funktioniert "weniger" besser?

### 1. Klarheit statt Redundanz
Die KI muss nicht durch überflüssigen Text "wühlen":

**Vorher (87 Wörter):**
> "Die Funktion NavigationBerechnung empfängt Eingabedaten von der vorgelagerten Funktion ZielEingabe, welche die Zieladresse des Nutzers verarbeitet hat. Nach der Berechnung der optimalen Route unter Berücksichtigung aktueller Verkehrsinformationen..."

**Nachher (12 Wörter):**
```
FN:ZielEingabe.001 -fl-> FN:NavigationBerechnung.001 (Verkehrsdaten)
FN:NavigationBerechnung.001 -fl-> FN:RouteAnzeigen.001 (Routenplan)
```

### 2. Struktur statt Prosa
Die KI "sieht" Muster sofort:
- Abhängigkeiten als Pfeile (`->`)
- Typen als Präfixe (`FN:`, `RQ:`, `MOD:`)
- Beziehungen explizit benannt

### 3. Semantische IDs
`NavigationBerechnung.FUNKTION.001` ist **selbsterklärend**:
- Name: NavigationBerechnung
- Typ: FUNKTION
- Eindeutig: 001

Statt kryptischer UUIDs wie `a7f3c9d2-4e8b-11ef-8c42-...`

---

## Praktischer Nutzen: Größere Systeme bearbeitbar

**Vorher (Volltext-Format):**
- Maximale Spezifikation: ~70 Komponenten
- Darüber: KI "vergisst" Teile, macht Fehler
- Lösung: System aufteilen, manuell zusammenführen ❌

**Nachher (Kompakt-Format):**
- Maximale Spezifikation: ~220 Komponenten
- Gesamtsystem passt in ein Kontextfenster
- KI bearbeitet konsistent das gesamte System ✓

**Reales Beispiel:**
- Fahrzeugspezifikation mit 200 Funktionen
- Vollständige Umbenennung einer Komponente
- 47 Abhängigkeiten automatisch aktualisiert
- 0 manuelle Nacharbeiten

---

## Bonus: Kosteneffizienz

Als willkommener Nebeneffekt:

**Kontextfenster-Nutzung = Kosten**
- 69% weniger Tokens → 69% geringere API-Kosten
- 30% schnellere Antworten → weniger Rechenzeit

**Bei 10.000 Spezifikations-Updates pro Monat:**
- Einsparung: ~470€/Jahr

**Aber der Hauptgewinn ist:**
- ✓ Größere Systeme bearbeitbar
- ✓ Höhere Präzision
- ✓ Weniger manuelle Nacharbeit

---

## Lessons Learned

### 1. Kompression ≠ Qualitätsverlust
Durch intelligentes Design: **mehr Information in weniger Platz**

### 2. KI bevorzugt Struktur
Klare Muster schlagen ausschweifende Beschreibungen

### 3. Systematisches Testen zahlt sich aus
480 Benchmark-Tests haben das optimale Format identifiziert

### 4. Das Kontextfenster ist der Flaschenhals
Nicht die KI-Leistung, sondern der verfügbare Platz limitiert

---

## Fazit

**Mit optimierter Datendarstellung:**
- ✓ 3× mehr Spezifikation im gleichen Kontextfenster
- ✓ 100% Erfolgsrate (statt 79%)
- ✓ Komplexe Systeme mit 200+ Komponenten vollständig bearbeitbar
- ✓ Bonus: 69% Kosteneinsparung

**Die wichtigste Erkenntnis:**

Das Kontextfenster ist wie ein Koffer – man kann mehr einpacken, wenn man intelligent faltet, statt alles hineinzuwerfen.

---

**Mehr Details:**
- GitHub-Repository mit Benchmark-Daten
- Kontakt: andreas@siglochconsulting.com

#KI #AI #SystemsEngineering #Spezifikation #Effizienz #PromptEngineering #Innovation

---

*Basierend auf echtem Forschungsprojekt, Oktober 2025, 480+ Benchmark-Tests*
