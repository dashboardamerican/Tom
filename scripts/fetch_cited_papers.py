#!/usr/bin/env python3

import csv
import hashlib
import html
import json
import re
import shlex
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple
from urllib.parse import quote, urljoin, urlparse


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_ROOT = ROOT / "citation_downloads"
METADATA_DIR = OUTPUT_ROOT / "metadata"
PDF_DIR = OUTPUT_ROOT / "papers"
DATASET_DIR = OUTPUT_ROOT / "datasets"
LOG_DIR = OUTPUT_ROOT / "logs"

SOURCE_PAPERS = [
    {
        "source_id": "plos_one_2024_satellite_survey",
        "source_title": "Unstructured satellite survey detects up to 20% of archaeological sites in coastal valleys of southern Peru",
        "path": ROOT / "papers" / "Snyder_Haas_2024_PLoS_ONE_Satellite_Survey.txt",
        "kind": "plos_txt",
    },
    {
        "source_id": "quaternary_research_2023_climate_violence",
        "source_title": "Climate change intensified violence in the south-central Andean highlands from 1.5 to 0.5 ka",
        "path": ROOT / "papers" / "Snyder_Haas_2023_Quaternary_Research_Climate_Violence.pdf",
        "kind": "qua_pdf",
    },
]

PAPER_TYPES = {
    "journal-article",
    "posted-content",
    "proceedings-article",
    "report",
    "dissertation",
    "reference-entry",
    "preprint",
}

DATA_FILE_EXTENSIONS = {
    ".csv",
    ".doc",
    ".docx",
    ".json",
    ".pdf",
    ".tab",
    ".tsv",
    ".txt",
    ".xls",
    ".xlsx",
    ".zip",
}

DATA_URL_KEYWORDS = (
    "appendix",
    "dataset",
    "data",
    "dryad",
    "figshare",
    "osf",
    "pangaea",
    "supp",
    "supplement",
    "supplemental",
    "supplementary",
    "supporting-information",
    "zenodo",
)

SKIP_QUA_LINES = {
    "https://doi.org/10.1017/qua.2023.23 Published online by Cambridge University Press",
    "T.J. Snyder and R. Haas",
    "Climate change intensified Andean violence, 1.5-0.5 ka",
    "Climate change intensified Andean violence, 1.5–0.5 ka",
}

DOI_URL_RE = re.compile(r"https?://(?:dx\.)?doi\.org/(10\.\d{4,9}/[^\s\"'<>]+)", re.I)
DOI_RE = re.compile(r"(10\.\d{4,9}/[-._;()/:A-Z0-9]+)", re.I)
SPACEY_DOI_RE = re.compile(r"(10\.\d{4,9}/[-._;()/:A-Z0-9 ]+)", re.I)
URL_RE = re.compile(r"https?://[^\s\"'<>]+", re.I)
HREF_RE = re.compile(r"""href=["']([^"'#]+)["']""", re.I)
INITIALS_RE = r"[A-Z](?:\.-?[A-Z]|\.[A-Z])*\."
PERSON_START_RE = re.compile(rf"^(?:[^\W\d_][^,]{{0,60}}), {INITIALS_RE}")
ORG_START_RE = re.compile(r"^(?:U\.S\. Geological Survey), \d{4}")
VAN_DER_RE = re.compile(rf"^van der Leeuw, {INITIALS_RE}")
YEAR_RE = re.compile(r"\b\d{4}[a-z]?[\.,]")
TOKEN_RE = re.compile(r"[a-z0-9]+")


@dataclass
class Reference:
    source_id: str
    source_title: str
    ref_index: int
    raw_reference: str


def normalize_space(text: str) -> str:
    return " ".join(text.split())


def normalize_text(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def slugify(value: str, limit: int = 120) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")
    return slug[:limit] or "item"


def run_command(args: Sequence[str], *, text: bool = True, input_text: Optional[str] = None) -> str:
    result = subprocess.run(
        list(args),
        check=True,
        capture_output=True,
        text=text,
        input=input_text,
    )
    return result.stdout


def run_shell(command: str, *, text: bool = True) -> str:
    return run_command(["/bin/zsh", "-lc", command], text=text)


def curl_text(url: str, *, headers: Optional[Sequence[str]] = None, retries: int = 2) -> str:
    cmd = ["curl", "-L", "--silent", "--show-error", "--compressed", "--max-time", "25"]
    for header in headers or ():
        cmd.extend(["-H", header])
    cmd.append(url)
    shell_cmd = " ".join(shlex.quote(part) for part in cmd)
    for attempt in range(retries + 1):
        try:
            return run_shell(shell_cmd, text=True)
        except subprocess.CalledProcessError:
            if attempt >= retries:
                raise
            time.sleep(1.0 + attempt)
    raise RuntimeError(f"curl failed for {url}")


def curl_json(url: str) -> Dict:
    return json.loads(curl_text(url))


def curl_download(url: str, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = " ".join(
        shlex.quote(part)
        for part in [
            "curl",
            "-L",
            "--silent",
            "--show-error",
            "--compressed",
            "--max-time",
            "40",
            url,
            "-o",
            str(output_path),
        ]
    )
    run_shell(cmd, text=False)


def file_mime_type(path: Path) -> str:
    return run_command(["file", "-b", "--mime-type", str(path)]).strip()


def is_pdf(path: Path) -> bool:
    try:
        mime = file_mime_type(path)
    except subprocess.CalledProcessError:
        return False
    return mime == "application/pdf" or path.read_bytes().startswith(b"%PDF")


def clean_reference_text(text: str) -> str:
    text = re.sub(
        r"PLOS ONE \| https://doi\.org/10\.1371/journal\.pone\.[^\n]+?Satellite survey detects up to 20% of archaeological sites in southern Peru",
        " ",
        text,
        flags=re.I,
    )
    text = normalize_space(text)
    text = re.sub(r"https?://\s+", "https://", text)
    text = text.replace("http://dx.doi. org/", "http://dx.doi.org/")
    text = text.replace("https:// doi.org/", "https://doi.org/")
    text = text.replace("doi.org/ ", "doi.org/")
    text = text.replace("huntergatherers", "hunter-gatherers")
    return text


def extract_plos_references(path: Path) -> List[Reference]:
    text = path.read_text()
    refs_text = text[text.index("References") :]
    refs = []
    matches = list(re.finditer(r"(?m)^\s*([1-9][0-9]?)\.\s*$", refs_text))
    for idx, match in enumerate(matches):
        ref_num = int(match.group(1))
        body_start = match.end()
        body_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(refs_text)
        raw = clean_reference_text(refs_text[body_start:body_end])
        refs.append(
            Reference(
                source_id="plos_one_2024_satellite_survey",
                source_title=SOURCE_PAPERS[0]["source_title"],
                ref_index=ref_num,
                raw_reference=raw,
            )
        )
    return refs


def extract_qua_references(path: Path) -> List[Reference]:
    text = run_command(["pdftotext", str(path), "-"])
    refs_text = text[text.index("REFERENCES") + len("REFERENCES") :]
    lines = [normalize_space(line) for line in refs_text.splitlines()]

    entries: List[str] = []
    current: List[str] = []

    for idx, line in enumerate(lines):
        if not line or line in SKIP_QUA_LINES or line.isdigit():
            continue

        current_has_year = bool(current and YEAR_RE.search(" ".join(current)))
        lookahead = " ".join(lines[idx : idx + 3])
        author_like = (
            PERSON_START_RE.match(line)
            or ORG_START_RE.match(line)
            or VAN_DER_RE.match(line)
        )
        is_start = bool(author_like and YEAR_RE.search(lookahead) and (not current or current_has_year))

        if "(Ed" in line:
            is_start = False

        if is_start:
            if current:
                entries.append(clean_reference_text(" ".join(current)))
            current = [line]
        elif current:
            current.append(line)

    if current:
        entries.append(clean_reference_text(" ".join(current)))

    refs = []
    for ref_num, raw in enumerate(entries, start=1):
        refs.append(
            Reference(
                source_id="quaternary_research_2023_climate_violence",
                source_title=SOURCE_PAPERS[1]["source_title"],
                ref_index=ref_num,
                raw_reference=raw,
            )
        )
    return refs


def extract_all_references() -> List[Reference]:
    refs: List[Reference] = []
    refs.extend(extract_plos_references(SOURCE_PAPERS[0]["path"]))
    refs.extend(extract_qua_references(SOURCE_PAPERS[1]["path"]))
    return refs


def find_doi(reference_text: str) -> Optional[str]:
    text = clean_reference_text(reference_text)
    for regex in (DOI_URL_RE, DOI_RE, SPACEY_DOI_RE):
        match = regex.search(text)
        if match:
            doi = match.group(1).replace(" ", "").rstrip(").,;]")
            return doi.lower()
    return None


def get_crossref_item_title(item: Dict) -> str:
    titles = item.get("title") or []
    return normalize_space(titles[0]) if titles else ""


def get_crossref_year(item: Dict) -> Optional[int]:
    for key in ("published-print", "published-online", "created", "issued"):
        parts = item.get(key, {}).get("date-parts") or []
        if parts and parts[0]:
            return int(parts[0][0])
    return None


def reference_year(reference_text: str) -> Optional[int]:
    match = re.search(r"\b(19|20)\d{2}[a-z]?[\.,]", reference_text)
    if match:
        return int(match.group(0)[:4])
    return None


def reference_first_author(reference_text: str) -> str:
    return normalize_text(reference_text.split(",", 1)[0])


def title_overlap_score(title: str, reference_text: str) -> float:
    norm_title = normalize_text(title)
    norm_ref = normalize_text(reference_text)
    if not norm_title:
        return 0.0
    if norm_title in norm_ref:
        return 1.0
    title_tokens = [token for token in TOKEN_RE.findall(norm_title) if len(token) > 3]
    if not title_tokens:
        return 0.0
    matched = sum(1 for token in set(title_tokens) if token in norm_ref)
    return matched / max(1, len(set(title_tokens)))


def choose_crossref_candidate(items: Iterable[Dict], reference_text: str) -> Tuple[Optional[Dict], float]:
    best_item = None
    best_score = -1.0
    ref_year = reference_year(reference_text)
    ref_author = reference_first_author(reference_text)
    ref_norm = normalize_text(reference_text)

    for item in items:
        title = get_crossref_item_title(item)
        overlap = title_overlap_score(title, reference_text)
        score = overlap * 100.0

        cand_year = get_crossref_year(item)
        if ref_year and cand_year == ref_year:
            score += 15.0
        elif ref_year and cand_year and abs(cand_year - ref_year) == 1:
            score += 5.0

        authors = item.get("author") or []
        if authors:
            family = normalize_text(authors[0].get("family", ""))
            if family and family in ref_author:
                score += 10.0
            elif family and family in ref_norm:
                score += 4.0

        if item.get("type") in PAPER_TYPES:
            score += 3.0

        score += min(float(item.get("score", 0.0)) / 25.0, 4.0)

        if score > best_score:
            best_item = item
            best_score = score

    return best_item, best_score


def crossref_lookup(doi: str) -> Optional[Dict]:
    url = f"https://api.crossref.org/works/{quote(doi, safe='')}"
    try:
        data = curl_json(url)
    except Exception:
        return None
    return data.get("message")


def crossref_search(reference_text: str) -> Tuple[Optional[Dict], float]:
    url = f"https://api.crossref.org/works?rows=5&query.bibliographic={quote(reference_text)}"
    try:
        data = curl_json(url)
    except Exception:
        return None, 0.0
    items = data.get("message", {}).get("items", [])
    if not items:
        return None, 0.0
    return choose_crossref_candidate(items, reference_text)


def openalex_lookup(doi: str) -> Optional[Dict]:
    doi_url = f"https://doi.org/{doi}"
    url = f"https://api.openalex.org/works?filter=doi:{quote(doi_url, safe='')}"
    try:
        data = curl_json(url)
    except Exception:
        return None
    results = data.get("results") or []
    return results[0] if results else None


def collect_pdf_urls(openalex_item: Optional[Dict], crossref_item: Optional[Dict]) -> List[str]:
    urls: List[str] = []

    def add(url: Optional[str]) -> None:
        if url and url not in urls:
            urls.append(url)

    if openalex_item:
        best = openalex_item.get("best_oa_location") or {}
        add(best.get("pdf_url"))
        for location in openalex_item.get("locations") or []:
            add((location or {}).get("pdf_url"))

    if crossref_item:
        for link in crossref_item.get("link") or []:
            url = link.get("URL")
            content_type = (link.get("content-type") or "").lower()
            if url and (content_type == "application/pdf" or url.lower().endswith(".pdf")):
                add(url)

    return urls


def collect_landing_urls(doi: Optional[str], openalex_item: Optional[Dict], crossref_item: Optional[Dict]) -> List[str]:
    urls: List[str] = []

    def add(url: Optional[str]) -> None:
        if url and url not in urls:
            urls.append(url)

    if openalex_item:
        best = openalex_item.get("best_oa_location") or {}
        add(best.get("landing_page_url"))
        for location in openalex_item.get("locations") or []:
            add((location or {}).get("landing_page_url"))

    if crossref_item:
        for link in crossref_item.get("link") or []:
            add(link.get("URL"))
        resource = (crossref_item.get("resource") or {}).get("primary", {})
        add(resource.get("URL"))
        relation = crossref_item.get("relation") or {}
        for values in relation.values():
            if isinstance(values, list):
                for entry in values:
                    add((entry or {}).get("id"))

    if doi:
        add(f"https://doi.org/{doi}")

    return urls


def reference_basename(doi: Optional[str], title: str, reference_text: str) -> str:
    if doi:
        return slugify(doi.replace("/", "_"))
    if title:
        return slugify(title)
    digest = hashlib.sha1(reference_text.encode("utf-8")).hexdigest()[:12]
    return f"ref_{digest}"


def download_pdf(pdf_urls: Sequence[str], output_path: Path) -> Tuple[str, str]:
    for url in pdf_urls:
        tmp_path = output_path.with_suffix(".tmp")
        try:
            curl_download(url, tmp_path)
        except Exception:
            continue
        if is_pdf(tmp_path):
            output_path.parent.mkdir(parents=True, exist_ok=True)
            tmp_path.replace(output_path)
            return "downloaded", url
        tmp_path.unlink(missing_ok=True)
    return "not_found", ""


def looks_like_data_url(url: str) -> bool:
    parsed = urlparse(url)
    lower_url = url.lower()
    suffix = Path(parsed.path).suffix.lower()
    if suffix in DATA_FILE_EXTENSIONS:
        return True
    return any(keyword in lower_url for keyword in DATA_URL_KEYWORDS)


def extract_candidate_links(html_text: str, base_url: str) -> List[str]:
    links: List[str] = []

    def add(url: str) -> None:
        if not url or url.startswith(("mailto:", "javascript:", "#")):
            return
        absolute = urljoin(base_url, html.unescape(url))
        if absolute not in links:
            links.append(absolute)

    for href in HREF_RE.findall(html_text):
        add(href)
    for url in URL_RE.findall(html_text):
        add(url)
    return links


def download_datasets(base_name: str, landing_urls: Sequence[str]) -> Tuple[List[str], List[str]]:
    saved_files: List[str] = []
    interesting_urls: List[str] = []

    for landing_url in landing_urls[:2]:
        try:
            html_text = curl_text(landing_url)
        except Exception:
            continue

        for candidate in extract_candidate_links(html_text, landing_url):
            if candidate in interesting_urls or not looks_like_data_url(candidate):
                continue
            interesting_urls.append(candidate)

    dataset_dir = DATASET_DIR / base_name
    for index, url in enumerate(interesting_urls[:8], start=1):
        parsed = urlparse(url)
        suffix = Path(parsed.path).suffix.lower()
        if suffix not in DATA_FILE_EXTENSIONS:
            continue
        filename = Path(parsed.path).name or f"dataset_{index}{suffix or '.bin'}"
        filename = slugify(Path(filename).stem, limit=100) + suffix
        output_path = dataset_dir / filename
        if output_path.exists():
            saved_files.append(str(output_path))
            continue
        try:
            curl_download(url, output_path)
        except Exception:
            output_path.unlink(missing_ok=True)
            continue
        mime = file_mime_type(output_path)
        if mime == "text/html":
            output_path.unlink(missing_ok=True)
            continue
        saved_files.append(str(output_path))

    return saved_files, interesting_urls


def reference_source_dir(ref: Reference) -> Path:
    return PDF_DIR / ref.source_id


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def main() -> int:
    for directory in (OUTPUT_ROOT, METADATA_DIR, PDF_DIR, DATASET_DIR, LOG_DIR):
        directory.mkdir(parents=True, exist_ok=True)

    references = extract_all_references()
    raw_refs_path = METADATA_DIR / "raw_references.json"
    write_json(
        raw_refs_path,
        [
            {
                "source_id": ref.source_id,
                "source_title": ref.source_title,
                "ref_index": ref.ref_index,
                "raw_reference": ref.raw_reference,
            }
            for ref in references
        ],
    )

    resolved_rows: List[Dict[str, str]] = []
    doi_cache: Dict[str, Dict[str, str]] = {}

    for idx, ref in enumerate(references, start=1):
        print(f"[{idx}/{len(references)}] Resolving {ref.source_id} ref {ref.ref_index}", file=sys.stderr)

        doi = find_doi(ref.raw_reference)
        crossref_item = crossref_lookup(doi) if doi else None
        resolved_via = "doi_in_reference" if crossref_item else ""
        search_confidence = ""

        if not crossref_item:
            candidate, confidence = crossref_search(ref.raw_reference)
            search_confidence = f"{confidence:.2f}"
            if candidate and confidence >= 45.0:
                crossref_item = candidate
                doi = (candidate.get("DOI") or "").lower() or doi
                resolved_via = "crossref_search"
            elif doi:
                resolved_via = "doi_in_reference_unresolved"
            else:
                resolved_via = "unresolved"

        title = get_crossref_item_title(crossref_item or {})
        work_type = (crossref_item or {}).get("type", "")
        year = get_crossref_year(crossref_item or {})
        is_paper = work_type in PAPER_TYPES if work_type else False

        if doi and doi in doi_cache:
            cached = doi_cache[doi].copy()
            cached.update(
                {
                    "source_id": ref.source_id,
                    "source_title": ref.source_title,
                    "ref_index": str(ref.ref_index),
                    "raw_reference": ref.raw_reference,
                    "resolved_via": cached.get("resolved_via", resolved_via),
                }
            )
            resolved_rows.append(cached)
            continue

        openalex_item = openalex_lookup(doi) if doi else None

        base_name = reference_basename(doi, title, ref.raw_reference)
        pdf_path = reference_source_dir(ref) / f"{base_name}.pdf"
        pdf_urls = collect_pdf_urls(openalex_item, crossref_item)
        pdf_status = "skipped_nonpaper" if work_type and work_type not in PAPER_TYPES else "not_found"
        pdf_url = ""

        if pdf_urls and (is_paper or not work_type):
            if not pdf_path.exists():
                pdf_status, pdf_url = download_pdf(pdf_urls, pdf_path)
            else:
                pdf_status = "downloaded"
                pdf_url = pdf_urls[0]

        landing_urls = collect_landing_urls(doi, openalex_item, crossref_item)
        dataset_files: List[str] = []
        dataset_urls: List[str] = []
        if pdf_status == "downloaded" or (openalex_item and (openalex_item.get("open_access") or {}).get("is_oa")):
            dataset_files, dataset_urls = download_datasets(base_name, landing_urls)

        row = {
            "source_id": ref.source_id,
            "source_title": ref.source_title,
            "ref_index": str(ref.ref_index),
            "raw_reference": ref.raw_reference,
            "doi": doi or "",
            "title": title,
            "type": work_type,
            "year": str(year or ""),
            "resolved_via": resolved_via,
            "search_confidence": search_confidence,
            "paper_like": "yes" if is_paper else "no",
            "pdf_status": pdf_status,
            "pdf_path": str(pdf_path) if pdf_path.exists() else "",
            "pdf_url": pdf_url,
            "landing_urls": " | ".join(landing_urls),
            "dataset_files": " | ".join(dataset_files),
            "dataset_urls": " | ".join(dataset_urls),
        }
        resolved_rows.append(row)
        if doi:
            doi_cache[doi] = row.copy()

        time.sleep(0.25)

    manifest_path = OUTPUT_ROOT / "manifest.tsv"
    with manifest_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(resolved_rows[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(resolved_rows)

    summary = {
        "total_references": len(references),
        "downloaded_pdfs": sum(1 for row in resolved_rows if row["pdf_status"] == "downloaded"),
        "rows_with_datasets": sum(1 for row in resolved_rows if row["dataset_files"]),
        "unresolved_rows": sum(1 for row in resolved_rows if row["resolved_via"] == "unresolved"),
    }
    write_json(LOG_DIR / "summary.json", summary)
    print(json.dumps(summary, indent=2))
    print(f"Manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
