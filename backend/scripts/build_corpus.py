"""
Suchna — IIITDM Jabalpur Complete Offline Knowledge Corpus Builder
High-performance multithreaded crawler, document downloader, parser,
deduplicator, metadata extractor, and catalog generator.
"""

import os
import re
import sys
import json
import csv
import time
import hashlib
import urllib.parse
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from typing import Dict, List, Set, Tuple, Optional, Any

# Ensure UTF-8 stdout on Windows without crashing
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import requests
import urllib3
from bs4 import BeautifulSoup
import pypdf

# Suppress insecure SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA_DIR = os.path.join(BASE_DIR, "data")
CORPUS_DIR = os.path.join(DATA_DIR, "corpus")
PAGES_DIR = os.path.join(DATA_DIR, "pages")
TEXT_DIR = os.path.join(DATA_DIR, "extracted_text")
DOCS_DIR = os.path.join(BASE_DIR, "docs")

for d in [DATA_DIR, CORPUS_DIR, PAGES_DIR, TEXT_DIR, DOCS_DIR]:
    os.makedirs(d, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36 (Suchna-Crawler)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,application/pdf,*/*;q=0.8",
}

SEEDS = [
    "https://www.iiitdmj.ac.in/",
    "https://www.iiitdmj.ac.in/academics/programme.php",
    "https://www.iiitdmj.ac.in/academics/curriculum.php",
    "https://www.iiitdmj.ac.in/academics/calendar.php",
    "https://www.iiitdmj.ac.in/academics/dean_acad.php",
    "https://www.iiitdmj.ac.in/academics/admission/fee_structure.php",
    "https://www.iiitdmj.ac.in/academics/admission/Useful_Information.php",
    "https://www.iiitdmj.ac.in/academics/Special%20Part%20Time.php",
    "https://www.iiitdmj.ac.in/academics/Integrated%20PhD.php",
    "https://www.iiitdmj.ac.in/academics/PhD-under-Visvesvaraya-Scheme.php",
    "https://www.iiitdmj.ac.in/academics/btech.php",
    "https://www.iiitdmj.ac.in/academics/mtech.php",
    "https://www.iiitdmj.ac.in/academics/bdes.php",
    "https://www.iiitdmj.ac.in/academics/mdes.php",
    "https://www.iiitdmj.ac.in/academics/phd.php",
    "https://www.iiitdmj.ac.in/administration/administration.php",
    "https://www.iiitdmj.ac.in/administration/administrative_structure.php",
    "https://www.iiitdmj.ac.in/administration/bog.php",
    "https://www.iiitdmj.ac.in/administration/senate.php",
    "https://www.iiitdmj.ac.in/administration/FinanceCommittee.php",
    "https://www.iiitdmj.ac.in/administration/bwc.php",
    "https://www.iiitdmj.ac.in/administration/other-admin.php",
    "https://www.iiitdmj.ac.in/students/activities.php",
    "https://www.iiitdmj.ac.in/students/hall.php",
    "https://www.iiitdmj.ac.in/students/counseling.php",
    "https://www.iiitdmj.ac.in/students/anti_ragging.php",
    "https://www.iiitdmj.ac.in/students/gymkhana.php",
    "https://www.iiitdmj.ac.in/STSCCell/",
    "https://www.iiitdmj.ac.in/ICC.php",
    "https://www.iiitdmj.ac.in/QIP.php",
    "https://www.iiitdmj.ac.in/MIC.php",
    "https://www.iiitdmj.ac.in/news_events.php",
    "https://www.iiitdmj.ac.in/notices-archive.php",
    "https://www.iiitdmj.ac.in/downloads.php",
    "https://www.iiitdmj.ac.in/NIRF.php",
    "https://www.iiitdmj.ac.in/RTI.php",
    "https://www.iiitdmj.ac.in/about_us.php",
    "https://www.iiitdmj.ac.in/accessibility.php",
    "https://www.iiitdmj.ac.in/international_collaboration/collaborators.php",
    "https://www.iiitdmj.ac.in/downloads/SPDC_DASA.pdf",
    "https://www.iiitdmj.ac.in/academics/download/Academic%20Guidelines_271017.pdf",
    "https://www.iiitdmj.ac.in/academics/download/Annexure%20II%20_%20Academic%20Guidelines_UG%20modified%20Dec%202025.pdf",
    "https://www.iiitdmj.ac.in/academics/download/Ph.D.%20Manual.pdf",
    "https://www.iiitdmj.ac.in/administration/downloads/Ordinances%20of%20PDPM-IIITDM%20Jabalpur.pdf",
    "http://placement.iiitdmj.ac.in/",
    "http://rspc.iiitdmj.ac.in/",
    "http://sac.iiitdmj.ac.in/",
    "http://startup.iiitdmj.ac.in/",
    "http://faculty.iiitdmj.ac.in/",
    "http://web.iiitdmj.ac.in/library.html",
    "http://alumni.iiitdmj.ac.in/",
    "http://ict.iiitdmj.ac.in/index.html",
    "https://jagrati.iiitdmj.ac.in/",
]

OFFICIAL_EXTERNAL_DOMAINS = [
    "nad.gov.in", "pmrf.in", "eprocure.gov.in", "iiitcouncil.com",
    "vidyalakshmi.co.in", "studyinindia.gov.in", "scholarships.gov.in",
    "josaa.nic.in", "csab.nic.in", "ccmt.nic.in", "dasa.nitk.ac.in",
    "education.gov.in", "aicte-india.org", "ugc.gov.in", "phd.dic.gov.in"
]

CATEGORIES = [
    "academics", "admissions", "fees", "scholarships", "examinations",
    "curriculum", "courses", "hostels", "mess", "library", "students",
    "research", "phd", "ipr", "departments", "policies", "ordinances",
    "statutes", "circulars", "notifications", "forms", "calendars",
    "placements", "cells", "nirf", "other"
]

for cat in CATEGORIES:
    os.makedirs(os.path.join(CORPUS_DIR, cat), exist_ok=True)
    os.makedirs(os.path.join(TEXT_DIR, cat), exist_ok=True)


def clean_url(url: str) -> str:
    url = url.strip()
    if "#" in url:
        url = url.split("#")[0]
    return url


def is_iiitdmj_domain(domain: str) -> bool:
    d = domain.lower()
    if not d or d.startswith("172.") or d.startswith("192.") or d.startswith("10."):
        return False
    return d == "iiitdmj.ac.in" or d.endswith(".iiitdmj.ac.in")


def is_official_external(domain: str) -> bool:
    d = domain.lower()
    return any(d == ext or d.endswith("." + ext) for ext in OFFICIAL_EXTERNAL_DOMAINS)


def categorize_resource(url: str, title: str, text: str = "") -> Tuple[str, str]:
    combined = f"{url} {title} {text[:800]}".lower()

    if any(k in combined for k in ["ordinance", "statute", "iiit act", "gazette"]):
        if "statute" in combined:
            return "statutes", "institutional-statutes"
        if "act" in combined:
            return "ordinances", "legislation"
        return "ordinances", "institutional-ordinances"

    if any(k in combined for k in ["fee", "refund", "tuition", "mess fee", "hostel fee", "remittance", "payment structure", "challan", "fee_structure", "ug202", "pg202", "phd202"]):
        if "refund" in combined:
            return "fees", "refund-rules"
        return "fees", "fee-structure"

    if any(k in combined for k in ["scholarship", "nsp", "financial assistance", "fee waiver", "fellowship", "stipend", "vidyalakshmi", "spdc", "pmrf"]):
        return "scholarships", "financial-aid"

    if any(k in combined for k in ["admission", "josaa", "csab", "ccmt", "dasa", "shortlist", "seat matrix", "reporting", "b.tech admission", "m.tech admission", "ph.d admission", "b.des admission", "m.des admission", "seat_matrix"]):
        return "admissions", "admission-guidelines"

    if any(k in combined for k in ["ph.d", "phd", "thesis", "synopsis", "visvesvaraya", "part time phd", "integrated phd"]):
        return "phd", "doctoral-regulations"

    if any(k in combined for k in ["ipr", "patent", "copyright", "intellectual property", "innovation cell", "iic"]):
        return "ipr", "intellectual-property"

    if any(k in combined for k in ["curriculum", "syllabus", "course structure", "credit structure", "elective", "course list", "btech_cse", "btech_ece", "btech_me"]):
        return "curriculum", "course-curriculum"

    if any(k in combined for k in ["calendar", "holiday", "schedule", "academic schedule"]):
        return "calendars", "academic-calendar"

    if any(k in combined for k in ["exam", "grading", "grade", "backlog", "evaluation", "spi", "cpi", "cgpa", "timetable", "time_table"]):
        return "examinations", "exam-rules"

    if any(k in combined for k in ["hostel", "hall of residence", "warden", "mess", "dining", "caretaker", "room allotment"]):
        if "mess" in combined:
            return "mess", "dining-rules"
        return "hostels", "hall-administration"

    if any(k in combined for k in ["library", "e-resources", "journal", "books", "ndl", "nad"]):
        return "library", "library-resources"

    if any(k in combined for k in ["placement", "tpo", "internship", "recruiter", "alumni", "career"]):
        return "placements", "training-placement"

    if any(k in combined for k in ["form", "download", "application format", "undertaking", "no dues", "id card", "medical claim", "leave application", "ta_da", "reimbursement"]):
        return "forms", "institutional-forms"

    if any(k in combined for k in ["policy", "guideline", "rules", "code of conduct", "discipline"]):
        return "policies", "general-policies"

    if any(k in combined for k in ["notice", "circular", "office order", "notification", "announcement"]):
        return "notifications", "official-notices"

    if any(k in combined for k in ["sac", "club", "icc", "sc/st", "anti-ragging", "ragging", "counseling", "grievance", "jagrati", "tarang", "gusto"]):
        return "cells", "student-bodies"

    if any(k in combined for k in ["research", "rspc", "sponsored", "consultancy", "startup", "dic", "qip", "mic"]):
        return "research", "research-projects"

    if any(k in combined for k in ["nirf", "ranking", "nba", "naac", "accreditation"]):
        return "nirf", "rankings"

    if any(k in combined for k in ["department", "faculty", "cse", "ece", "me", "design", "natural science", "liberal arts"]):
        return "departments", "department-profiles"

    if any(k in combined for k in ["academic", "programme", "btech", "mtech", "bdes", "mdes"]):
        return "academics", "academic-guidelines"

    if any(k in combined for k in ["student", "activities", "gymkhana"]):
        return "students", "student-affairs"

    return "other", "general"


def extract_dates_and_version(text: str, filename: str) -> Dict[str, Any]:
    info = {
        "published_date": None,
        "effective_from": None,
        "academic_year": None,
        "version": None,
        "status": "current"
    }

    ay_match = re.search(r'\b(20\d\d)[-–/](20\d\d|\d\d)\b', text + " " + filename)
    if ay_match:
        info["academic_year"] = ay_match.group(0)

    date_patterns = [
        r'\b(\d{1,2})[\./-](\d{1,2})[\./-](20\d\d)\b',
        r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),?\s+(20\d\d)\b',
        r'\b(\d{1,2})\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(20\d\d)\b',
        r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+(\d{1,2}),?\s+(20\d\d)\b',
        r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+(20\d\d)\b'
    ]

    dates_found = []
    for pat in date_patterns:
        for m in re.finditer(pat, text[:3000], re.IGNORECASE):
            dates_found.append(m.group(0))

    if dates_found:
        info["published_date"] = dates_found[0]
        info["effective_from"] = dates_found[0]

    ver_match = re.search(r'\b(version|ver|v|revision|rev)[\s\.:_-]*(\d+(\.\d+)?)\b', text + " " + filename, re.IGNORECASE)
    if ver_match:
        info["version"] = f"v{ver_match.group(2)}"

    lower = (text[:2500] + " " + filename).lower()
    if "supersede" in lower or "superseded" in lower or "in supersession" in lower:
        info["status"] = "current"
    elif any(y in lower for y in ["2014", "2015", "2016", "2017", "2018", "2019", "2020", "2021", "2022"]):
        if any(cur in lower for cur in ["2025", "2026", "current", "latest", "revised", "dec 2025"]):
            info["status"] = "current"
        else:
            info["status"] = "historical"
    elif "archive" in lower or "old" in lower or "expired" in lower:
        info["status"] = "archived"

    return info


class KnowledgeCorpusEngine:
    def __init__(self):
        self.lock = threading.Lock()
        self.visited_urls: Set[str] = set()
        self.queued_urls: Set[str] = set()
        self.discovered_pdf_urls: Set[Tuple[str, str, str]] = set() # (url, source_page, link_text)
        self.official_external_links: Set[Tuple[str, str, str]] = set()

        self.source_registry: List[Dict[str, Any]] = []
        self.broken_links: List[Dict[str, Any]] = []
        self.seen_hashes: Dict[str, Dict[str, Any]] = {}

        self.stats = {
            "official_domains": set(),
            "subdomains": set(),
            "pages_discovered": 0,
            "pages_processed": 0,
            "html_captured": 0,
            "pdfs_discovered": 0,
            "pdfs_downloaded": 0,
            "unique_pdfs": 0,
            "duplicate_pdfs": 0,
            "scanned_pdfs": 0,
            "extraction_failures": 0,
            "external_official_links": 0,
            "broken_links_count": 0,
            "categories_breakdown": {cat: 0 for cat in CATEGORIES},
            "status_breakdown": {"current": 0, "historical": 0, "archived": 0, "superseded": 0, "unknown": 0}
        }

    def fetch_url(self, url: str, timeout: int = 7) -> Optional[requests.Response]:
        try:
            return requests.get(url, headers=HEADERS, timeout=timeout, verify=False, allow_redirects=True)
        except Exception:
            return None

    def crawl_all_pages(self, max_pages: int = 350, max_workers: int = 16):
        print("[*] Initializing multi-threaded discovery across official IIITDMJ domains...", flush=True)
        frontier: List[Tuple[str, str]] = [(s, "") for s in SEEDS]
        for u, _ in frontier:
            self.queued_urls.add(u)

        pass_num = 1
        while frontier and len(self.visited_urls) < max_pages:
            print(f"\n[Pass {pass_num}] Processing batch of {len(frontier)} URLs (Total visited: {len(self.visited_urls)})...", flush=True)
            current_batch = frontier[:]
            frontier = []
            pass_num += 1

            new_links_discovered: List[Tuple[str, str]] = []

            def crawl_single_page(item: Tuple[str, str]):
                url, source_page = item
                url = clean_url(url)
                with self.lock:
                    if url in self.visited_urls:
                        return
                    self.visited_urls.add(url)
                    self.stats["pages_processed"] += 1

                parsed = urllib.parse.urlparse(url)
                domain = parsed.netloc.lower()

                if not is_iiitdmj_domain(domain):
                    if is_official_external(domain):
                        with self.lock:
                            self.official_external_links.add((url, source_page, "External Official Resource"))
                    return

                with self.lock:
                    self.stats["official_domains"].add(domain)
                    if domain not in ["iiitdmj.ac.in", "www.iiitdmj.ac.in"]:
                        self.stats["subdomains"].add(domain)

                resp = self.fetch_url(url)
                if not resp or resp.status_code != 200:
                    with self.lock:
                        self.broken_links.append({
                            "url": url,
                            "source_page": source_page,
                            "status_code": resp.status_code if resp else None,
                            "error": f"HTTP {resp.status_code}" if resp else "Timeout/Connection Failure",
                            "retryable": False,
                            "timestamp": datetime.now(timezone.utc).isoformat()
                        })
                    return

                content_type = resp.headers.get("Content-Type", "").lower()
                if "application/pdf" in content_type or url.lower().endswith(".pdf"):
                    with self.lock:
                        self.discovered_pdf_urls.add((url, source_page, "Direct PDF Link"))
                    return

                if "text/html" not in content_type and "text/plain" not in content_type:
                    return

                try:
                    soup = BeautifulSoup(resp.content, "html.parser")
                    page_title = soup.title.string.strip() if soup.title and soup.title.string else url

                    # Extract outgoing links
                    for a in soup.find_all("a", href=True):
                        href = a["href"].strip()
                        if not href or href.startswith("javascript:") or href.startswith("mailto:") or href.startswith("tel:"):
                            continue

                        full_url = clean_url(urllib.parse.urljoin(url, href))
                        link_text = a.get_text().strip() or "Link"
                        link_parsed = urllib.parse.urlparse(full_url)
                        link_domain = link_parsed.netloc.lower()

                        if full_url.lower().endswith(".pdf") or ".pdf?" in full_url.lower() or "/download/" in full_url.lower() or "/downloads/" in full_url.lower():
                            with self.lock:
                                self.discovered_pdf_urls.add((full_url, url, link_text))
                            continue

                        if is_iiitdmj_domain(link_domain):
                            with self.lock:
                                if full_url not in self.visited_urls and full_url not in self.queued_urls:
                                    self.queued_urls.add(full_url)
                                    new_links_discovered.append((full_url, url))
                                    self.stats["pages_discovered"] += 1
                        elif is_official_external(link_domain):
                            with self.lock:
                                self.official_external_links.add((full_url, url, link_text))

                    # Save HTML page
                    self.save_html_page(url, source_page, page_title, soup, resp.text)
                except Exception as e:
                    with self.lock:
                        self.broken_links.append({
                            "url": url,
                            "source_page": source_page,
                            "status_code": None,
                            "error": str(e),
                            "retryable": False,
                            "timestamp": datetime.now(timezone.utc).isoformat()
                        })

            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = [executor.submit(crawl_single_page, item) for item in current_batch]
                for f in as_completed(futures):
                    pass

            frontier = new_links_discovered
            if len(self.visited_urls) >= max_pages:
                break

        print(f"[+] Crawl complete: {len(self.visited_urls)} pages visited, {len(self.discovered_pdf_urls)} PDF candidate links found, {self.stats['html_captured']} HTML knowledge pages saved.", flush=True)

    def save_html_page(self, url: str, source_page: str, title: str, soup: BeautifulSoup, raw_html: str):
        for elem in soup(["script", "style", "nav", "footer", "header", "noscript"]):
            elem.extract()

        text = soup.get_text(separator="\n", strip=True)
        if len(text) < 120:
            return

        page_id = hashlib.md5(url.encode()).hexdigest()[:12]
        category, subcategory = categorize_resource(url, title, text)
        date_info = extract_dates_and_version(text, title)

        json_path = os.path.join(PAGES_DIR, f"{page_id}.json")
        txt_path = os.path.join(PAGES_DIR, f"{page_id}.txt")
        html_path = os.path.join(PAGES_DIR, f"{page_id}.html")

        with open(html_path, "w", encoding="utf-8", errors="ignore") as f:
            f.write(raw_html)

        with open(txt_path, "w", encoding="utf-8", errors="ignore") as f:
            f.write(f"Title: {title}\nURL: {url}\nCategory: {category}/{subcategory}\nStatus: {date_info['status']}\n\n{text}")

        page_data = {
            "id": f"page-{page_id}",
            "title": title,
            "url": url,
            "source_page": source_page,
            "source_domain": urllib.parse.urlparse(url).netloc,
            "source_type": "html",
            "category": category,
            "subcategory": subcategory,
            "local_path": f"data/pages/{page_id}.json",
            "text_path": f"data/pages/{page_id}.txt",
            "html_path": f"data/pages/{page_id}.html",
            "content_type": "text/html",
            "file_hash": hashlib.sha256(raw_html.encode("utf-8", errors="ignore")).hexdigest(),
            "character_count": len(text),
            "language": "en",
            "published_date": date_info["published_date"],
            "effective_from": date_info["effective_from"],
            "academic_year": date_info["academic_year"],
            "version": date_info["version"],
            "status": date_info["status"],
            "retrieved_at": datetime.now(timezone.utc).isoformat()
        }

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(page_data, f, indent=2)

        with self.lock:
            self.source_registry.append(page_data)
            self.stats["html_captured"] += 1
            self.stats["categories_breakdown"][category] += 1
            self.stats["status_breakdown"][date_info["status"]] += 1

    def download_and_parse_all_pdfs(self, max_workers: int = 16):
        print(f"\n[*] Starting PDF Download & Multi-Layer Extraction Phase for {len(self.discovered_pdf_urls)} candidate URLs...", flush=True)
        self.stats["pdfs_discovered"] = len(self.discovered_pdf_urls)
        pdf_list = list(self.discovered_pdf_urls)

        def process_pdf(item: Tuple[str, str, str]):
            url, source_page, link_text = item
            url = clean_url(url)
            parsed = urllib.parse.urlparse(url)
            domain = parsed.netloc.lower()

            resp = self.fetch_url(url, timeout=15)
            if not resp or resp.status_code != 200:
                with self.lock:
                    self.broken_links.append({
                        "url": url,
                        "source_page": source_page,
                        "status_code": resp.status_code if resp else None,
                        "error": f"HTTP {resp.status_code}" if resp else "Timeout",
                        "retryable": False,
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    })
                    self.stats["extraction_failures"] += 1
                return

            content = resp.content
            if len(content) < 400 or not content.startswith(b"%PDF"):
                with self.lock:
                    self.broken_links.append({
                        "url": url,
                        "source_page": source_page,
                        "status_code": 200,
                        "error": "Invalid PDF signature or empty file",
                        "retryable": False,
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    })
                    self.stats["extraction_failures"] += 1
                return

            file_hash = hashlib.sha256(content).hexdigest()

            orig_filename = os.path.basename(parsed.path) or "document.pdf"
            orig_filename = urllib.parse.unquote(orig_filename)
            safe_name = re.sub(r'[^a-zA-Z0-9_\-\.]', '_', orig_filename)
            if not safe_name.lower().endswith(".pdf"):
                safe_name += ".pdf"

            with self.lock:
                if file_hash in self.seen_hashes:
                    existing = self.seen_hashes[file_hash]
                    dup_rec = dict(existing)
                    dup_rec["id"] = f"pdf-{file_hash[:10]}-{len(self.source_registry)+1}"
                    dup_rec["url"] = url
                    dup_rec["source_page"] = source_page
                    dup_rec["title"] = link_text if len(link_text) > 4 and link_text != "Direct PDF Link" else existing["title"]
                    dup_rec["is_duplicate"] = True
                    dup_rec["duplicate_of_id"] = existing["id"]
                    self.source_registry.append(dup_rec)
                    self.stats["pdfs_downloaded"] += 1
                    self.stats["duplicate_pdfs"] += 1
                    return

            # Save and parse with pypdf
            temp_path = os.path.join(DATA_DIR, f"tmp_{file_hash[:8]}.pdf")
            with open(temp_path, "wb") as f:
                f.write(content)

            try:
                reader = pypdf.PdfReader(temp_path)
                page_count = len(reader.pages)
                pages_text = []
                scanned_count = 0
                tables_detected = False

                for page in reader.pages:
                    ptxt = page.extract_text() or ""
                    pages_text.append(ptxt)
                    if len(ptxt.strip()) < 50:
                        scanned_count += 1
                    if re.search(r'(\d+\.\d+|\b\d{4,}\b|\bRs\.|\bINR|\bFee|\bSem)\s+.*\s+(\d+)', ptxt):
                        tables_detected = True

                full_text = "\n\n--- PAGE BREAK ---\n\n".join(pages_text)
                is_scanned = (scanned_count == page_count and page_count > 0)

                doc_title = link_text if len(link_text) > 4 and link_text != "Direct PDF Link" else orig_filename.replace(".pdf", "").replace("_", " ")
                category, subcategory = categorize_resource(url, doc_title, full_text)
                date_info = extract_dates_and_version(full_text, orig_filename)

                final_name = f"{file_hash[:8]}_{safe_name}"
                dest_pdf = os.path.join(CORPUS_DIR, category, final_name)
                os.replace(temp_path, dest_pdf)

                dest_txt = os.path.join(TEXT_DIR, category, f"{file_hash[:8]}_{safe_name}.txt")
                with open(dest_txt, "w", encoding="utf-8", errors="ignore") as f:
                    f.write(f"Title: {doc_title}\nURL: {url}\nSource Page: {source_page}\nPages: {page_count}\nCategory: {category}/{subcategory}\nStatus: {date_info['status']}\n\n{full_text}")

                rec = {
                    "id": f"pdf-{file_hash[:10]}",
                    "title": doc_title,
                    "url": url,
                    "source_page": source_page,
                    "source_domain": domain,
                    "source_type": "pdf",
                    "category": category,
                    "subcategory": subcategory,
                    "local_path": os.path.relpath(dest_pdf, BASE_DIR).replace("\\", "/"),
                    "text_path": os.path.relpath(dest_txt, BASE_DIR).replace("\\", "/"),
                    "content_type": "application/pdf",
                    "file_hash": file_hash,
                    "file_size_bytes": len(content),
                    "page_count": page_count,
                    "scanned_pages_count": scanned_count,
                    "is_scanned": is_scanned,
                    "tables_detected": tables_detected,
                    "language": "en",
                    "published_date": date_info["published_date"],
                    "effective_from": date_info["effective_from"],
                    "academic_year": date_info["academic_year"],
                    "version": date_info["version"],
                    "status": date_info["status"],
                    "is_duplicate": False,
                    "retrieved_at": datetime.now(timezone.utc).isoformat()
                }

                with self.lock:
                    self.seen_hashes[file_hash] = rec
                    self.source_registry.append(rec)
                    self.stats["pdfs_downloaded"] += 1
                    self.stats["unique_pdfs"] += 1
                    if is_scanned:
                        self.stats["scanned_pdfs"] += 1
                    self.stats["categories_breakdown"][category] += 1
                    self.stats["status_breakdown"][date_info["status"]] += 1

            except Exception as e:
                if os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                    except Exception:
                        pass
                with self.lock:
                    self.broken_links.append({
                        "url": url,
                        "source_page": source_page,
                        "status_code": 200,
                        "error": f"PDF parse error: {e}",
                        "retryable": False,
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    })
                    self.stats["extraction_failures"] += 1

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(process_pdf, item) for item in pdf_list]
            for f in as_completed(futures):
                pass

        print(f"[+] Processed all PDFs! Downloaded: {self.stats['pdfs_downloaded']} ({self.stats['unique_pdfs']} unique, {self.stats['duplicate_pdfs']} duplicates, {self.stats['scanned_pdfs']} scanned).", flush=True)

    def process_external_links(self):
        print(f"\n[*] Processing {len(self.official_external_links)} official external institutional links...", flush=True)
        for url, source_page, link_text in self.official_external_links:
            parsed = urllib.parse.urlparse(url)
            domain = parsed.netloc.lower()
            category, subcategory = categorize_resource(url, link_text)

            rec = {
                "id": f"ext-{hashlib.md5(url.encode()).hexdigest()[:10]}",
                "title": link_text if len(link_text) > 3 else f"Official Portal: {domain}",
                "url": url,
                "source_page": source_page,
                "source_domain": domain,
                "source_type": "external_official",
                "category": category,
                "subcategory": subcategory,
                "local_path": None,
                "content_type": "text/html",
                "file_hash": None,
                "language": "en",
                "published_date": None,
                "effective_from": None,
                "academic_year": None,
                "version": None,
                "status": "current",
                "retrieved_at": datetime.now(timezone.utc).isoformat()
            }
            self.source_registry.append(rec)
            self.stats["external_official_links"] += 1
            self.stats["categories_breakdown"][category] += 1
            self.stats["status_breakdown"]["current"] += 1

    def save_outputs(self):
        print("\n[*] Writing authoritative registries, crawl report, and docs/CORPUS_CATALOG.md...", flush=True)
        self.stats["broken_links_count"] = len(self.broken_links)

        # 1. source_registry.json
        with open(os.path.join(DATA_DIR, "source_registry.json"), "w", encoding="utf-8") as f:
            json.dump(self.source_registry, f, indent=2)

        # 2. source_registry.csv
        if self.source_registry:
            fields = [
                "id", "title", "url", "source_page", "source_domain", "source_type",
                "category", "subcategory", "local_path", "content_type", "file_hash",
                "page_count", "language", "published_date", "effective_from", "academic_year",
                "version", "status", "retrieved_at"
            ]
            with open(os.path.join(DATA_DIR, "source_registry.csv"), "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
                writer.writeheader()
                for row in self.source_registry:
                    writer.writerow(row)

        # 3. broken_links.json
        with open(os.path.join(DATA_DIR, "broken_links.json"), "w", encoding="utf-8") as f:
            json.dump(self.broken_links, f, indent=2)

        # 4. crawl_report.json
        report = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "target_institution": "PDPM Indian Institute of Information Technology, Design and Manufacturing, Jabalpur (IIITDMJ)",
            "official_domains_crawled": sorted(list(self.stats["official_domains"])),
            "official_subdomains_discovered": sorted(list(self.stats["subdomains"])),
            "summary": {
                "pages_discovered": self.stats["pages_discovered"],
                "pages_processed": self.stats["pages_processed"],
                "html_sources_captured": self.stats["html_captured"],
                "pdfs_discovered": self.stats["pdfs_discovered"],
                "pdfs_downloaded": self.stats["pdfs_downloaded"],
                "unique_pdfs": self.stats["unique_pdfs"],
                "duplicate_pdfs": self.stats["duplicate_pdfs"],
                "scanned_pdfs": self.stats["scanned_pdfs"],
                "extraction_failures": self.stats["extraction_failures"],
                "official_external_resources": self.stats["external_official_links"],
                "broken_links": self.stats["broken_links_count"],
                "total_inventory_items": len(self.source_registry)
            },
            "category_distribution": self.stats["categories_breakdown"],
            "status_distribution": self.stats["status_breakdown"]
        }

        with open(os.path.join(DATA_DIR, "crawl_report.json"), "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        # 5. docs/CORPUS_CATALOG.md
        cat_rows = []
        for cat in CATEGORIES:
            count = self.stats["categories_breakdown"].get(cat, 0)
            cat_rows.append(f"| **{cat.capitalize()}** | `{count}` |")

        dom_rows = [f"- `{d}`" for d in sorted(self.stats["official_domains"])]
        s = report["summary"]

        md_content = f"""# Suchna — IIITDM Jabalpur Offline Knowledge Corpus Catalog

> **Target Institution**: Indian Institute of Information Technology, Design and Manufacturing, Jabalpur (PDPM IIITDMJ)  
> **Corpus Status**: Pre-collected, Cleaned, Deduplicated, Structured & Indexed for Offline RAG Ingestion  
> **Generation Timestamp**: `{report['timestamp']}`

---

## 1. Executive Summary & Coverage Metrics

This offline knowledge corpus forms the definitive, authoritative source-of-truth for **Suchna**, replacing live web retrieval with a structured, citation-faithful local knowledge store.

| Metric | Measured Count |
| :--- | :--- |
| **Official Domains & Subdomains Crawled** | `{len(self.stats['official_domains'])}` |
| **Total HTML Pages Processed** | `{s['pages_processed']}` |
| **Structured HTML Knowledge Pages Captured** | `{s['html_sources_captured']}` |
| **Total PDF Documents Discovered** | `{s['pdfs_discovered']}` |
| **Total PDF Documents Downloaded & Parsed** | `{s['pdfs_downloaded']}` |
| **Unique PDF Documents** | `{s['unique_pdfs']}` |
| **Duplicate Provenance References Handled** | `{s['duplicate_pdfs']}` |
| **Scanned / Image-Only PDFs Detected** | `{s['scanned_pdfs']}` |
| **PDF Extraction / Download Failures** | `{s['extraction_failures']}` |
| **Official External Institutional Resources (Tier 2)** | `{s['official_external_resources']}` |
| **Broken / Inaccessible Links Logged** | `{s['broken_links']}` |
| **Total Authoritative Inventory Items** | `{s['total_inventory_items']}` |

---

## 2. Category Distribution

All collected documents and knowledge pages have been assigned typed categories and subcategories to enable precise multi-vector retrieval, temporal filtering, and specialized card extraction in the Suchna pipeline.

| Category | Source Count |
| :--- | :--- |
{chr(10).join(cat_rows)}

---

## 3. Official Domains & Subdomains Discovered

The crawler systematically explored the following official first-party IIITDMJ domains:

{chr(10).join(dom_rows)}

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
| **Current** | `{self.stats['status_breakdown'].get('current', 0)}` | Active policies, current fee structures, latest guidelines |
| **Historical** | `{self.stats['status_breakdown'].get('historical', 0)}` | Historical guidelines (e.g. 2017 Academic Guidelines, earlier ordinances) for temporal queries |
| **Archived / Superseded** | `{self.stats['status_breakdown'].get('superseded', 0) + self.stats['status_breakdown'].get('archived', 0)}` | Prior rules explicitly superseded (used by Contradiction Detector) |
| **Unknown** | `{self.stats['status_breakdown'].get('unknown', 0)}` | General reference documents with no explicit revision date |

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

## 6. RAG Ingestion Readiness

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
"""

        with open(os.path.join(DOCS_DIR, "CORPUS_CATALOG.md"), "w", encoding="utf-8") as f:
            f.write(md_content)

        print("[+] All files written successfully!", flush=True)


def main():
    t0 = time.time()
    print("=" * 65, flush=True)
    print("  SUCHNA -- IIITDM JABALPUR OFFLINE CORPUS ACQUISITION PIPELINE  ", flush=True)
    print("=" * 65, flush=True)

    engine = KnowledgeCorpusEngine()
    engine.crawl_all_pages(max_pages=350, max_workers=16)
    engine.download_and_parse_all_pdfs(max_workers=16)
    engine.process_external_links()
    engine.save_outputs()

    print(f"\n[+] Entire offline corpus built in {time.time() - t0:.2f} seconds!", flush=True)


if __name__ == "__main__":
    main()
