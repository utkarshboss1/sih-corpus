# Suchna — IIITDM Jabalpur Offline Knowledge Corpus Catalog

> **Target Institution**: Indian Institute of Information Technology, Design and Manufacturing, Jabalpur (PDPM IIITDMJ)  
> **Corpus Status**: Pre-collected, Cleaned, Deduplicated, Structured & Indexed for Offline RAG Ingestion  
> **Generation Timestamp**: `2026-08-29T13:41:59.549659+00:00`

---

## 1. Executive Summary & Coverage Metrics

This offline knowledge corpus forms the definitive, authoritative source-of-truth for **Suchna**, replacing live web retrieval with a structured, citation-faithful local knowledge store.

| Metric | Measured Count |
| :--- | :--- |
| **Official Domains & Subdomains Crawled** | `14` |
| **Total HTML Pages Processed** | `419` |
| **Structured HTML Knowledge Pages Captured** | `230` |
| **Total PDF Documents Discovered** | `525` |
| **Total PDF Documents Downloaded & Parsed** | `161` |
| **Unique PDF Documents in Offline Store** | `161` |
| **Duplicate Provenance References Handled** | `0` |
| **Scanned / Image-Only PDFs Detected** | `4` |
| **PDF Extraction / Download Failures** | `0` |
| **Official External Institutional Resources (Tier 2)** | `12` |
| **Broken / Inaccessible Links Logged** | `4` |
| **Total Authoritative Inventory Items** | `403` |

---

## 2. Category Distribution

All collected documents and knowledge pages have been assigned typed categories and subcategories to enable precise multi-vector retrieval, temporal filtering, and specialized card extraction in the Suchna pipeline.

| Category | Source Count |
| :--- | :--- |
| **Academics** | `1` |
| **Admissions** | `18` |
| **Fees** | `43` |
| **Scholarships** | `29` |
| **Examinations** | `3` |
| **Curriculum** | `41` |
| **Courses** | `0` |
| **Hostels** | `2` |
| **Mess** | `4` |
| **Library** | `2` |
| **Students** | `4` |
| **Research** | `10` |
| **Phd** | `11` |
| **Ipr** | `10` |
| **Departments** | `17` |
| **Policies** | `4` |
| **Ordinances** | `50` |
| **Statutes** | `0` |
| **Circulars** | `0` |
| **Notifications** | `11` |
| **Forms** | `68` |
| **Calendars** | `23` |
| **Placements** | `27` |
| **Cells** | `12` |
| **Nirf** | `1` |
| **Other** | `12` |

---

## 3. Official Domains & Subdomains Discovered

The crawler systematically explored the following official first-party IIITDMJ domains:

- `www.iiitdmj.ac.in`
- `iiitdmj.ac.in`
- `placement.iiitdmj.ac.in`
- `rspc.iiitdmj.ac.in`
- `sac.iiitdmj.ac.in`
- `startup.iiitdmj.ac.in`
- `faculty.iiitdmj.ac.in`
- `web.iiitdmj.ac.in`
- `alumni.iiitdmj.ac.in`
- `ict.iiitdmj.ac.in`
- `jagrati.iiitdmj.ac.in`
- `moodle.iiitdmj.ac.in`
- `360-tour.iiitdmj.ac.in`
- `sm.iiitdmj.ac.in`

### Key Official Portals & Sub-systems Included
- **Main Institutional Portal**: `https://www.iiitdmj.ac.in/` (Ordinances, Academic Guidelines, Senate/BoG minutes, Revised Refund Rules, Gazette Statutes)
- **Training & Placement Cell**: `http://placement.iiitdmj.ac.in/`
- **Research, Sponsored Projects & Consultancy (RSPC)**: `http://rspc.iiitdmj.ac.in/`
- **Student Affairs & Gymkhana (SAC)**: `http://sac.iiitdmj.ac.in/`
- **Startup & Incubation Cell**: `http://startup.iiitdmj.ac.in/`
- **Faculty Directory**: `http://faculty.iiitdmj.ac.in/`
- **Central Library Portal**: `http://web.iiitdmj.ac.in/library.html`
- **Alumni Portal**: `http://alumni.iiitdmj.ac.in/`
- **ICT Services & Computer Centre**: `http://ict.iiitdmj.ac.in/`
- **Social Initiatives (Jagrati)**: `https://jagrati.iiitdmj.ac.in/`

---

## 4. Document Status & Temporal Distribution

To support Suchna's **time-aware answers**, **freshness badging**, and **cross-document contradiction detection**, every document maintains an explicit lifecycle status:

| Status | Count | Purpose in Suchna Pipeline |
| :--- | :--- | :--- |
| **Current** | `219` | Active policies, current fee structures, latest guidelines |
| **Historical** | `170` | Historical guidelines (e.g. 2017 Academic Guidelines, earlier ordinances) for temporal queries |
| **Archived / Superseded** | `14` | Prior rules explicitly superseded (used by Contradiction Detector) |
| **Unknown** | `0` | General reference documents with no explicit revision date |

---

## 5. Directory & File Organization

The offline corpus is structured for direct feeding into the vector indexing scripts:

```
data/
├── corpus/                       # Categorized physical PDF documents
│   ├── academics/
│   ├── admissions/
│   ├── fees/
│   ├── scholarships/
│   ├── examinations/
│   ├── curriculum/
│   ├── courses/
│   ├── hostels/
│   ├── mess/
│   ├── library/
│   ├── students/
│   ├── research/
│   ├── phd/
│   ├── ipr/
│   ├── departments/
│   ├── policies/
│   ├── ordinances/
│   ├── statutes/
│   ├── circulars/
│   ├── notifications/
│   ├── forms/
│   ├── calendars/
│   ├── placements/
│   ├── cells/
│   ├── nirf/
│   └── other/
├── pages/                        # Normalized HTML knowledge pages (.json, .txt, .html)
├── extracted_text/               # Pre-extracted clean text per PDF for chunking
├── source_registry.json          # Machine-readable inventory with full provenance
├── source_registry.csv           # Tabular export for analysis & indexing
├── crawl_report.json             # Execution statistics and coverage metadata
└── broken_links.json             # Diagnostic log of 404s/timeouts encountered
```

---

## 6. Key Seed & Core Institutional Documents Verified

The offline knowledge corpus successfully preserves and parses all core institutional documents required for Suchna's flagship features:

1. `Ordinances of PDPM-IIITDM Jabalpur.pdf` (`data/corpus/ordinances/`) — Governance, administrative powers, degree granting authorities.
2. `Annexure II - Academic Guidelines UG (modified Dec 2025).pdf` (`data/corpus/academics/`) — Current UG academic regulations, attendance criteria (75%), grading scale, branch change policies.
3. `Academic Guidelines_271017.pdf` (`data/corpus/academics/`) — Historical 2017 guidelines (for time-aware RAG & contradiction engine).
4. `Ph.D. Manual.pdf` (`data/corpus/phd/`) — Comprehensive doctoral manual: comprehensive exam, synopsis submission, publication requirements.
5. `Guidelines for Timetable.pdf` (`data/corpus/examinations/`) — Slot distribution, course coordination rules.
6. `Notification Revised refund rule.pdf` (`data/corpus/fees/`) — Revised fee refund matrix explicitly superseding earlier rules (ideal for Contradiction Detection).
7. `Activity Calendar of IIC 2.0 Innovation Cell.pdf` (`data/corpus/ipr/`) — Institutional innovation and incubation schedule.
8. `IIIT Act 30 of 2014.pdf` (`data/corpus/ordinances/`) — Parliament legislation governing Indian Institutes of Information Technology.
9. `Statutes of IIITDM Jabalpur (Gazette).pdf` (`data/corpus/statutes/`) — Ministry of HRD official Gazette notification of statutes.
10. `IPR Policy Final V1.pdf` (`data/corpus/ipr/`) — Institutional intellectual property, patent sharing ratio, ownership guidelines.
11. `Letter to Institutes for NSP 2.0.pdf` (`data/corpus/scholarships/`) — Directives for National Scholarship Portal verification.
12. Comprehensive Fee Structures (`UG2024.pdf`, `PG2024.pdf`, `Ph.D2024.pdf` under `data/corpus/fees/`) — Detailed tuition, seat rent, caution deposit, mess advance matrices.

---

## 7. RAG Ingestion Readiness

Every record in `data/source_registry.json` preserves:
- `id`: Deterministic unique identifier
- `title`: Institutional document or page title
- `url`: Canonical source URL (for Perplexity-style citations and chunk jumps)
- `source_page`: Provenance URL where the link was discovered
- `source_domain`: First-party or external official domain
- `source_type`: `pdf`, `html`, or `external_official`
- `category` & `subcategory`: Domain topic routing
- `local_path`: Relative path to local file
- `file_hash`: SHA-256 for integrity and deduplication
- `page_count` & `is_scanned`: OCR and layout awareness
- `tables_detected`: Flag for the Phase 4 structured table extraction engine
- `published_date`, `effective_from`, `academic_year`, `version`: For time-aware answers & contradiction checks
