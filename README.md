# IIITDM Jabalpur Offline Knowledge Corpus (Suchna)

Authoritative, pre-collected, cleaned, categorized, and structured offline institutional knowledge corpus for **PDPM Indian Institute of Information Technology, Design and Manufacturing, Jabalpur (IIITDMJ)**.

Built for **Suchna** — Multilingual, contradiction-aware institutional knowledge assistant (Smart India Hackathon Track 2).

---

## 📊 Coverage Summary

- **Official Domains & Subdomains Crawled**: `14`
- **Total HTML Pages Crawled**: `419`
- **Structured HTML Knowledge Pages Captured**: `230`
- **Total PDF Documents Discovered**: `525`
- **Total PDF Documents Downloaded & Parsed**: `161`
- **Unique PDF Documents**: `161`
- **Extracted Text Files**: `161`
- **Scanned / Image-Only PDFs Detected**: `4`
- **Tier 2 Official External Institutional Resources**: `12`
- **Total Authoritative Inventory Items**: `403`

---

## 📂 Repository Structure

```
sih-corpus/
├── README.md                           ← This documentation
├── docs/
│   └── CORPUS_CATALOG.md               ← Detailed catalog with category tables and domain breakdown
├── data/
│   ├── source_registry.json            ← Machine-readable inventory with hashes, URLs, dates & metadata
│   ├── source_registry.csv             ← Tabular inventory export for spreadsheet analysis
│   ├── crawl_report.json               ← Discovery & crawl metrics and category distribution
│   ├── broken_links.json               ← Diagnostic log of 404s/timeouts encountered
│   ├── corpus/                         ← 161 categorized PDF documents
│   │   ├── academics/
│   │   ├── admissions/
│   │   ├── fees/
│   │   ├── scholarships/
│   │   ├── examinations/
│   │   ├── curriculum/
│   │   ├── hostels/
│   │   ├── mess/
│   │   ├── library/
│   │   ├── students/
│   │   ├── research/
│   │   ├── phd/
│   │   ├── ipr/
│   │   ├── departments/
│   │   ├── policies/
│   │   ├── ordinances/
│   │   ├── statutes/
│   │   ├── circulars/
│   │   ├── notifications/
│   │   ├── forms/
│   │   ├── calendars/
│   │   ├── placements/
│   │   ├── cells/
│   │   ├── nirf/
│   │   └── other/
│   ├── extracted_text/                 ← Text extracted per PDF with page boundaries
│   └── pages/                          ← 230 structured HTML knowledge pages (.json, .txt, .html)
└── backend/
    └── scripts/
        ├── build_corpus.py             ← Multi-threaded discovery and acquisition engine
        └── finalize_corpus.py          ← Metadata extractor, cataloger, and registry synthesizer
```

---

## 📑 Core Institutional Documents Included

1. **`Ordinances of PDPM-IIITDM Jabalpur.pdf`** (`data/corpus/ordinances/`) — Governance, administrative structure, degree granting authorities.
2. **`Annexure II - Academic Guidelines UG (modified Dec 2025).pdf`** (`data/corpus/academics/`) — Active UG academic regulations, attendance threshold (75%), grading, branch change rules.
3. **`Academic Guidelines_271017.pdf`** (`data/corpus/academics/`) — Historical 2017 guidelines (for time-aware RAG & contradiction detection).
4. **`Ph.D. Manual.pdf`** (`data/corpus/phd/`) — Complete doctoral guidelines: comprehensive exam, synopsis submission, publication policies.
5. **`Guidelines for Timetable.pdf`** (`data/corpus/examinations/`) — Slot distribution, course coordination.
6. **`Notification Revised refund rule.pdf`** (`data/corpus/fees/`) — Revised fee refund matrix explicitly superseding earlier rules.
7. **`Activity Calendar of IIC 2.0 Innovation Cell.pdf`** (`data/corpus/ipr/`) — Institutional innovation and incubation schedule.
8. **`IIIT Act 30 of 2014.pdf`** (`data/corpus/ordinances/`) — Parliament legislation governing Indian Institutes of Information Technology.
9. **`Statutes of IIITDM Jabalpur (Gazette).pdf`** (`data/corpus/statutes/`) — Ministry of HRD official Gazette notification of statutes.
10. **`IPR Policy Final V1.pdf`** (`data/corpus/ipr/`) — Institutional intellectual property & patent guidelines.
11. **`Letter to Institutes for NSP 2.0.pdf`** (`data/corpus/scholarships/`) — Directives for National Scholarship Portal verification.
12. **Comprehensive Fee Structures** (`UG2024.pdf`, `PG2024.pdf`, `Ph.D2024.pdf` under `data/corpus/fees/`) — Tuition, seat rent, caution deposit, mess advance.

---

## 🛠️ Usage in RAG Ingestion Pipeline

To load this corpus into vector storage (`pgvector` / JSONL store):

```python
import json

with open("data/source_registry.json", "r", encoding="utf-8") as f:
    registry = json.load(f)

for item in registry:
    doc_id = item["id"]
    title = item["title"]
    source_url = item["url"]
    category = item["category"]
    status = item["status"] # 'current', 'historical', 'archived'
    
    if item["source_type"] == "pdf" and item.get("text_path"):
        with open(item["text_path"], "r", encoding="utf-8") as tf:
            doc_text = tf.read()
        # Chunk text, embed with multilingual-e5-large, and insert into vector index
```
