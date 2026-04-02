#!/bin/zsh

set -euo pipefail

ROOT="${1:-/Users/nathaniyer/Desktop/Tom}"
OUT="$ROOT/citation_downloads_shell"
RAW_TSV="$OUT/metadata/raw_references.tsv"
MANIFEST="$OUT/manifest.tsv"

mkdir -p "$OUT/metadata" "$OUT/papers" "$OUT/datasets" "$OUT/logs"

python3 - <<'PY' > "$RAW_TSV"
import csv
import sys
from pathlib import Path

root = Path("/Users/nathaniyer/Desktop/Tom")
sys.path.insert(0, str(root / "scripts"))

from fetch_cited_papers import extract_all_references  # noqa: E402

writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
writer.writerow(["source_id", "source_title", "ref_index", "raw_reference"])
for ref in extract_all_references():
    writer.writerow([ref.source_id, ref.source_title, ref.ref_index, ref.raw_reference])
PY

urlencode() {
  python3 -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.stdin.read().strip()))'
}

field_clean() {
  tr '\t\n' '  '
}

extract_doi() {
  local text
  text="$(cat)"
  TEXT="$text" python3 -c '
import os, re
text = os.environ.get("TEXT", "")
text = re.sub(r"https?://\s+", "https://", text)
text = text.replace("http://dx.doi. org/", "http://dx.doi.org/")
text = text.replace("https:// doi.org/", "https://doi.org/")
text = text.replace("doi.org/ ", "doi.org/")
patterns = [
    re.compile(r"https?://(?:dx\.)?doi\.org/(10\.\d{4,9}/[^\s\"'"'"'<>]+)", re.I),
    re.compile(r"(10\.\d{4,9}/[-._;()/:A-Z0-9]+)", re.I),
]
for regex in patterns:
    match = regex.search(text)
    if match:
        print(match.group(1).rstrip(").,;]").lower())
        raise SystemExit(0)
print("")
'
}

resolve_crossref_search() {
  local ref="$1"
  local encoded_ref
  encoded_ref=$(printf '%s' "$ref" | urlencode)
  { curl -L --silent "https://api.crossref.org/works?rows=5&query.bibliographic=$encoded_ref" 2>/dev/null || true; } | REF="$ref" python3 -c '
import json, os, re, sys
ref = os.environ["REF"]
try:
    items = json.load(sys.stdin).get("message", {}).get("items", [])
except Exception:
    print("\t\t\t0")
    raise SystemExit(0)
def norm(text):
    return " ".join(re.findall(r"[a-z0-9]+", (text or "").lower()))
def item_title(item):
    titles = item.get("title") or []
    return titles[0] if titles else ""
def item_year(item):
    for key in ("published-print", "published-online", "created", "issued"):
        parts = item.get(key, {}).get("date-parts") or []
        if parts and parts[0]:
            return str(parts[0][0])
    return ""
def ref_year(text):
    m = re.search(r"\b(19|20)\d{2}[a-z]?[\.,]", text)
    return m.group(0)[:4] if m else ""
ref_norm = norm(ref)
ref_year_val = ref_year(ref)
best = None
best_score = 0.0
for item in items:
    title = item_title(item)
    title_norm = norm(title)
    title_tokens = [token for token in re.findall(r"[a-z0-9]+", title_norm) if len(token) > 3]
    overlap = 0.0
    if title_norm and title_norm in ref_norm:
        overlap = 1.0
    elif title_tokens:
        overlap = sum(1 for token in set(title_tokens) if token in ref_norm) / max(1, len(set(title_tokens)))
    score = overlap
    year = item_year(item)
    if ref_year_val and year == ref_year_val:
        score += 0.15
    authors = item.get("author") or []
    if authors:
        family = norm(authors[0].get("family", ""))
        if family and family in ref_norm:
            score += 0.10
    if score > best_score:
        best = item
        best_score = score
if best is None or best_score < 0.45:
    print("\t\t\t0")
    raise SystemExit(0)
title = item_title(best).replace("\t", " ").replace("\n", " ")
print((best.get("DOI") or "").lower() + "\t" + title + "\t" + (best.get("type") or "") + "\t" + f"{best_score:.2f}")
'
}

crossref_lookup() {
  local doi="$1"
  local encoded
  encoded=$(printf '%s' "$doi" | urlencode)
  { curl -L --silent "https://api.crossref.org/works/$encoded" 2>/dev/null || true; } | python3 -c '
import json, sys
try:
    item = json.load(sys.stdin)["message"]
except Exception:
    print("\t")
    raise SystemExit(0)
title = (item.get("title") or [""])[0].replace("\t", " ").replace("\n", " ")
print(title + "\t" + (item.get("type") or ""))
'
}

openalex_lookup() {
  local doi="$1"
  { curl -L --silent "https://api.openalex.org/works?filter=doi:https://doi.org/$doi" 2>/dev/null || true; } | python3 -c '
import json, sys
try:
    result = (json.load(sys.stdin).get("results") or [None])[0]
except Exception:
    result = None
if not result:
    print("false\t\t")
    raise SystemExit(0)
oa = result.get("open_access") or {}
best = result.get("best_oa_location") or {}
pdf = best.get("pdf_url") or ""
landing = best.get("landing_page_url") or ""
if not pdf:
    for location in result.get("locations") or []:
        if location and location.get("pdf_url"):
            pdf = location.get("pdf_url") or ""
            landing = landing or location.get("landing_page_url") or ""
            break
print(("true" if oa.get("is_oa") else "false") + "\t" + pdf + "\t" + landing)
'
}

dataset_candidates() {
  local landing_url="$1"
  { curl -L --silent "$landing_url" 2>/dev/null || true; } | BASE_URL="$landing_url" python3 -c '
import html, os, re, sys
from urllib.parse import urljoin
base_url = os.environ["BASE_URL"]
text = sys.stdin.read()
links = set()
def add(url):
    if not url or url.startswith(("mailto:", "javascript:", "#")):
        return
    absolute = urljoin(base_url, html.unescape(url))
    lower = absolute.lower()
    if any(lower.endswith(ext) for ext in [".csv", ".doc", ".docx", ".json", ".pdf", ".tab", ".tsv", ".txt", ".xls", ".xlsx", ".zip"]):
        links.add(absolute)
        return
    if any(keyword in lower for keyword in ["appendix", "dataset", "dryad", "figshare", "osf", "supplement", "supplemental", "supplementary", "supporting", "zenodo"]):
        links.add(absolute)
for href in re.findall(r"""href=["'"'"']([^"'"'"'#]+)["'"'"']""", text, re.I):
    add(href)
for url in re.findall(r"https?://[^\s\"'"'"'<>]+", text, re.I):
    add(url)
for link in sorted(links):
    print(link)
'
}

slugify() {
  local text
  text="$(cat)"
  TEXT="$text" python3 -c '
import os, re
text = os.environ.get("TEXT", "").strip().lower()
slug = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
print((slug or "item")[:120])
'
}

is_pdf_file() {
  local path="$1"
  [[ -f "$path" ]] || return 1
  local mime
  mime=$(file -b --mime-type "$path")
  [[ "$mime" == "application/pdf" ]]
}

printf 'source_id\tsource_title\tref_index\traw_reference\tdoi\ttitle\ttype\tresolved_via\tsearch_confidence\tpdf_status\tpdf_path\tpdf_url\tlanding_url\tdataset_files\n' > "$MANIFEST"

while IFS=$'\t' read -r source_id source_title ref_index raw_reference; do
  [[ "$source_id" == "source_id" ]] && continue

  doi=$(printf '%s' "$raw_reference" | extract_doi | tr -d '\n')
  title=""
  work_type=""
  resolved_via="unresolved"
  search_confidence=""

  if [[ -n "$doi" ]]; then
    lookup=$(crossref_lookup "$doi")
    title=${lookup%%$'\t'*}
    work_type=${lookup#*$'\t'}
    resolved_via="doi_in_reference"
  else
    result=$(resolve_crossref_search "$raw_reference")
    doi=${result%%$'\t'*}
    rest=${result#*$'\t'}
    title=${rest%%$'\t'*}
    rest=${rest#*$'\t'}
    work_type=${rest%%$'\t'*}
    search_confidence=${rest#*$'\t'}
    if [[ -n "$doi" ]]; then
      resolved_via="crossref_search"
    fi
  fi

  pdf_status="not_found"
  pdf_path=""
  pdf_url=""
  landing_url=""
  dataset_files=""

  if [[ -n "$doi" ]]; then
    oa=$(openalex_lookup "$doi")
    oa_flag=${oa%%$'\t'*}
    rest=${oa#*$'\t'}
    pdf_url=${rest%%$'\t'*}
    landing_url=${rest#*$'\t'}

    if [[ -n "$pdf_url" ]]; then
      base_name=$(printf '%s' "$doi" | tr '/' '_' | slugify)
      pdf_path="$OUT/papers/$source_id/$base_name.pdf"
      mkdir -p "$(dirname "$pdf_path")"
      if [[ ! -f "$pdf_path" ]]; then
        if curl -L --silent --show-error "$pdf_url" -o "$pdf_path"; then
          if is_pdf_file "$pdf_path"; then
            pdf_status="downloaded"
          else
            rm -f "$pdf_path"
          fi
        fi
      else
        pdf_status="downloaded"
      fi
    fi

    if [[ "$pdf_status" == "downloaded" && -n "$landing_url" ]]; then
      base_name=$(printf '%s' "$doi" | tr '/' '_' | slugify)
      ds_dir="$OUT/datasets/$base_name"
      mkdir -p "$ds_dir"
      count=0
      while IFS= read -r ds_url; do
        [[ -z "$ds_url" ]] && continue
        suffix="${ds_url##*.}"
        [[ "$suffix" == "$ds_url" ]] && continue
        filename=$(basename "${ds_url%%\?*}")
        filename="$(printf '%s' "${filename%.*}" | slugify).${filename##*.}"
        out_path="$ds_dir/$filename"
        if curl -L --silent --show-error "$ds_url" -o "$out_path"; then
          mime=$(file -b --mime-type "$out_path")
          if [[ "$mime" == "text/html" ]]; then
            rm -f "$out_path"
          else
            if [[ -n "$dataset_files" ]]; then
              dataset_files="$dataset_files | $out_path"
            else
              dataset_files="$out_path"
            fi
            count=$((count + 1))
          fi
        fi
        [[ $count -ge 5 ]] && break
      done < <(dataset_candidates "$landing_url")
    fi
  fi

  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
    "$(printf '%s' "$source_id" | field_clean)" \
    "$(printf '%s' "$source_title" | field_clean)" \
    "$(printf '%s' "$ref_index" | field_clean)" \
    "$(printf '%s' "$raw_reference" | field_clean)" \
    "$(printf '%s' "$doi" | field_clean)" \
    "$(printf '%s' "$title" | field_clean)" \
    "$(printf '%s' "$work_type" | field_clean)" \
    "$(printf '%s' "$resolved_via" | field_clean)" \
    "$(printf '%s' "$search_confidence" | field_clean)" \
    "$(printf '%s' "$pdf_status" | field_clean)" \
    "$(printf '%s' "$pdf_path" | field_clean)" \
    "$(printf '%s' "$pdf_url" | field_clean)" \
    "$(printf '%s' "$landing_url" | field_clean)" \
    "$(printf '%s' "$dataset_files" | field_clean)" \
    >> "$MANIFEST"

  sleep 0.2
done < "$RAW_TSV"

python3 - <<'PY' > "$OUT/logs/summary.json"
import csv
import json
from collections import Counter
from pathlib import Path

manifest = Path("/Users/nathaniyer/Desktop/Tom/citation_downloads_shell/manifest.tsv")
rows = list(csv.DictReader(manifest.open(), delimiter="\t"))
summary = {
    "total_rows": len(rows),
    "downloaded_pdfs": sum(1 for row in rows if row["pdf_status"] == "downloaded"),
    "with_datasets": sum(1 for row in rows if row["dataset_files"]),
    "resolved_via": Counter(row["resolved_via"] for row in rows),
}
print(json.dumps(summary, indent=2, default=dict))
PY

echo "Manifest: $MANIFEST"
