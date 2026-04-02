#!/usr/bin/env python3

import argparse
import json
import re
import sys


TOKEN_RE = re.compile(r"[a-z0-9]+")


def clean(text: str) -> str:
    return (text or "").replace("\t", " ").replace("\n", " ").strip()


def norm(text: str) -> str:
    return " ".join(TOKEN_RE.findall((text or "").lower()))


def ref_year(text: str) -> str:
    match = re.search(r"\b(19|20)\d{2}[a-z]?[\.,]", text or "")
    return match.group(0)[:4] if match else ""


def item_title(item: dict) -> str:
    titles = item.get("title") or []
    return clean(titles[0]) if titles else ""


def item_year(item: dict) -> str:
    for key in ("published-print", "published-online", "created", "issued"):
        parts = item.get(key, {}).get("date-parts") or []
        if parts and parts[0]:
            return str(parts[0][0])
    return ""


def score_item(item: dict, raw_reference: str) -> float:
    title = item_title(item)
    title_norm = norm(title)
    ref_norm = norm(raw_reference)
    title_tokens = [token for token in TOKEN_RE.findall(title_norm) if len(token) > 3]
    if title_norm and title_norm in ref_norm:
        overlap = 1.0
    elif title_tokens:
        overlap = sum(1 for token in set(title_tokens) if token in ref_norm) / max(1, len(set(title_tokens)))
    else:
        overlap = 0.0

    score = overlap
    if ref_year(raw_reference) and item_year(item) == ref_year(raw_reference):
        score += 0.15

    authors = item.get("author") or []
    if authors:
        family = norm(authors[0].get("family", ""))
        if family and family in ref_norm:
            score += 0.10

    return score


def emit(*fields: str) -> None:
    print("\t".join(clean(field) for field in fields))


def parse_crossref_lookup(args: argparse.Namespace) -> int:
    try:
        payload = json.load(sys.stdin)
        item = payload["message"]
        title = item_title(item)
        work_type = clean(item.get("type", ""))
    except Exception:
        title = ""
        work_type = ""

    emit(
        args.source_id,
        str(args.ref_index),
        args.raw_reference,
        args.doi.lower(),
        title,
        work_type,
        "doi_in_reference",
        "",
    )
    return 0


def parse_crossref_search(args: argparse.Namespace) -> int:
    try:
        payload = json.load(sys.stdin)
        items = payload.get("message", {}).get("items", [])
    except Exception:
        items = []

    best = None
    best_score = 0.0
    for item in items:
        score = score_item(item, args.raw_reference)
        if score > best_score:
            best = item
            best_score = score

    if best is None or best_score < 0.45:
        emit(
            args.source_id,
            str(args.ref_index),
            args.raw_reference,
            "",
            "",
            "",
            "unresolved",
            "0",
        )
        return 0

    emit(
        args.source_id,
        str(args.ref_index),
        args.raw_reference,
        clean(best.get("DOI", "")).lower(),
        item_title(best),
        clean(best.get("type", "")),
        "crossref_search",
        f"{best_score:.2f}",
    )
    return 0


def parse_openalex_pdf(args: argparse.Namespace) -> int:
    try:
        payload = json.load(sys.stdin)
        result = (payload.get("results") or [None])[0]
    except Exception:
        result = None

    if not result:
        emit(args.doi, "", "", "false")
        return 0

    best = result.get("best_oa_location") or {}
    pdf_url = clean(best.get("pdf_url", ""))
    landing_url = clean(best.get("landing_page_url", ""))
    if not pdf_url:
        for location in result.get("locations") or []:
            location = location or {}
            if location.get("pdf_url"):
                pdf_url = clean(location.get("pdf_url", ""))
                landing_url = landing_url or clean(location.get("landing_page_url", ""))
                break

    is_oa = (result.get("open_access") or {}).get("is_oa", False)
    emit(args.doi, pdf_url, landing_url, "true" if is_oa else "false")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="mode", required=True)

    lookup = subparsers.add_parser("crossref_lookup")
    lookup.add_argument("--source-id", required=True)
    lookup.add_argument("--ref-index", required=True)
    lookup.add_argument("--raw-reference", required=True)
    lookup.add_argument("--doi", required=True)
    lookup.set_defaults(func=parse_crossref_lookup)

    search = subparsers.add_parser("crossref_search")
    search.add_argument("--source-id", required=True)
    search.add_argument("--ref-index", required=True)
    search.add_argument("--raw-reference", required=True)
    search.set_defaults(func=parse_crossref_search)

    oa = subparsers.add_parser("openalex_pdf")
    oa.add_argument("--doi", required=True)
    oa.set_defaults(func=parse_openalex_pdf)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
