#!/usr/bin/env python3

from __future__ import annotations

import csv
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = ROOT / "site"
DATA_DIR = SITE_DIR / "data"

MAIN_NAMESPACES = [
    "http://purl.oclc.org/ooxml/spreadsheetml/main",
    "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
]
REL_NAMESPACES = [
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "http://purl.oclc.org/ooxml/officeDocument/relationships",
]


def qname(namespace: str, tag: str) -> str:
    return f"{{{namespace}}}{tag}"


def slugify(text: str) -> str:
    text = (text or "").strip().lower()
    text = text.replace("–", "-").replace("—", "-").replace("’", "'")
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_") or "field"


def dedupe_labels(labels: list[str]) -> list[str]:
    counts: Counter[str] = Counter()
    deduped: list[str] = []
    for label in labels:
        counts[label] += 1
        deduped.append(label if counts[label] == 1 else f"{label}_{counts[label]}")
    return deduped


def col_to_index(cell_ref: str) -> int:
    total = 0
    for char in cell_ref:
        if not char.isalpha():
            break
        total = total * 26 + (ord(char.upper()) - 64)
    return total - 1


def parse_xlsx(path: Path) -> list[dict[str, Any]]:
    with ZipFile(path) as workbook_zip:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in workbook_zip.namelist():
            shared_root = ET.fromstring(workbook_zip.read("xl/sharedStrings.xml"))
            for namespace in MAIN_NAMESPACES:
                items = shared_root.findall(f".//{qname(namespace, 'si')}")
                if not items:
                    continue
                for item in items:
                    parts: list[str] = []
                    for text_namespace in MAIN_NAMESPACES:
                        parts.extend(
                            node.text or ""
                            for node in item.findall(f".//{qname(text_namespace, 't')}")
                        )
                    shared_strings.append("".join(parts))
                break

        workbook_root = ET.fromstring(workbook_zip.read("xl/workbook.xml"))
        relationship_root = ET.fromstring(workbook_zip.read("xl/_rels/workbook.xml.rels"))
        relationship_map = {node.attrib["Id"]: node.attrib["Target"] for node in relationship_root}

        sheet_nodes: list[ET.Element] = []
        for namespace in MAIN_NAMESPACES:
            sheet_nodes = workbook_root.findall(f".//{qname(namespace, 'sheet')}")
            if sheet_nodes:
                break

        parsed_sheets: list[dict[str, Any]] = []
        for sheet in sheet_nodes:
            relationship_id = None
            for rel_namespace in REL_NAMESPACES:
                candidate = qname(rel_namespace, "id")
                if candidate in sheet.attrib:
                    relationship_id = sheet.attrib[candidate]
                    break
            if relationship_id is None:
                continue

            target = relationship_map[relationship_id]
            sheet_root = ET.fromstring(workbook_zip.read(f"xl/{target}"))

            row_nodes: list[ET.Element] = []
            for namespace in MAIN_NAMESPACES:
                row_nodes = sheet_root.findall(f".//{qname(namespace, 'row')}")
                if row_nodes:
                    break

            parsed_rows: list[dict[str, Any]] = []
            for row in row_nodes:
                cell_nodes: list[ET.Element] = []
                for namespace in MAIN_NAMESPACES:
                    cell_nodes = row.findall(qname(namespace, "c"))
                    if cell_nodes:
                        break

                values_by_index: dict[int, Any] = {}
                for cell in cell_nodes:
                    column_index = col_to_index(cell.attrib.get("r", "A1"))
                    cell_type = cell.attrib.get("t")

                    value_node = None
                    for namespace in MAIN_NAMESPACES:
                        value_node = cell.find(qname(namespace, "v"))
                        if value_node is not None:
                            break

                    value: Any = ""
                    if cell_type == "inlineStr":
                        inline_parts: list[str] = []
                        for namespace in MAIN_NAMESPACES:
                            inline_parts.extend(
                                node.text or ""
                                for node in cell.findall(f".//{qname(namespace, 't')}")
                            )
                        value = "".join(inline_parts)
                    elif value_node is not None:
                        raw_value = value_node.text or ""
                        if cell_type == "s":
                            value = shared_strings[int(raw_value)] if raw_value else ""
                        else:
                            value = raw_value

                    values_by_index[column_index] = value

                row_number = int(row.attrib.get("r", len(parsed_rows) + 1))
                width = max(values_by_index.keys(), default=-1) + 1
                values = [values_by_index.get(index, "") for index in range(width)]
                parsed_rows.append({"row_number": row_number, "values": values})

            parsed_sheets.append({"name": sheet.attrib["name"], "rows": parsed_rows})

        return parsed_sheets


def coerce_scalar(value: Any) -> Any:
    if not isinstance(value, str):
        return value

    value = value.strip()
    if value == "":
        return None

    lowered = value.lower()
    if lowered in {"nan", "null"}:
        return None

    numeric = value.replace(",", "")
    if re.fullmatch(r"-?\d+", numeric):
        try:
            return int(numeric)
        except ValueError:
            return value

    if re.fullmatch(r"-?\d+\.\d+", numeric):
        try:
            return float(numeric)
        except ValueError:
            return value

    return value


def load_sheet_table(
    path: Path,
    header_row: int,
    *,
    sheet_name: str | None = None,
    aliases: dict[str, str] | None = None,
) -> list[dict[str, Any]]:
    aliases = aliases or {}
    sheets = parse_xlsx(path)
    if sheet_name is None:
        sheet = sheets[0]
    else:
        sheet = next(candidate for candidate in sheets if candidate["name"] == sheet_name)

    rows = {row["row_number"]: row["values"] for row in sheet["rows"]}
    header_values = rows[header_row]
    cleaned_headers: list[str] = []
    for index, value in enumerate(header_values):
        header_text = aliases.get(str(value or "").strip(), str(value or "").strip())
        header_text = header_text or f"column_{index + 1}"
        cleaned_headers.append(slugify(header_text))
    cleaned_headers = dedupe_labels(cleaned_headers)

    records: list[dict[str, Any]] = []
    for row_number in sorted(rows):
        if row_number <= header_row:
            continue
        values = rows[row_number]
        padded = values + [""] * max(0, len(cleaned_headers) - len(values))
        record = {
            cleaned_headers[index]: coerce_scalar(padded[index])
            for index in range(len(cleaned_headers))
        }
        if all(value is None for value in record.values()):
            continue
        record["_row_number"] = row_number
        records.append(record)
    return records


def load_csv_table(path: Path, *, encoding: str = "latin-1") -> list[dict[str, Any]]:
    with path.open(newline="", encoding=encoding) as handle:
        reader = csv.DictReader(handle)
        records: list[dict[str, Any]] = []
        for index, row in enumerate(reader, start=2):
            normalized: dict[str, Any] = {}
            for key, value in row.items():
                normalized[slugify(key or "")] = coerce_scalar(value)
            normalized["_row_number"] = index
            records.append(normalized)
    return records


def relative_path(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def as_float(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).replace(",", ""))
    except ValueError:
        return None


def as_int(value: Any) -> int | None:
    if value is None:
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    try:
        return int(str(value).replace(",", ""))
    except ValueError:
        return None


def clean_number(value: float | int | None, digits: int = 0) -> str:
    if value is None:
        return "NA"
    if digits == 0:
        return f"{int(round(value)):,}"
    return f"{value:,.{digits}f}"


def first_present(record: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in record and record[key] not in {None, ""}:
            return record[key]
    return None


def sort_points_by(field: str, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(records, key=lambda item: (item.get(field) is None, item.get(field)))


def build_dataset_catalog(datasets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    catalog: list[dict[str, Any]] = []
    for dataset in datasets:
        catalog.append(
            {
                "id": dataset["id"],
                "title": dataset["title"],
                "subtitle": dataset["subtitle"],
                "question": dataset["question"],
                "record_count": dataset["record_count"],
                "field_count": dataset["field_count"],
                "source_path": dataset["source_path"],
                "key_fields": dataset["key_fields"],
                "notes": dataset["notes"],
            }
        )
    return catalog


def build_site_payload() -> dict[str, Any]:
    pnas_csv = ROOT / "tom_snyder_datasets" / "pnas_violence_2024" / "pnas.2410078121.sd01.csv"
    climate_xlsx = (
        ROOT / "tom_snyder_datasets" / "quaternary_research_2023" / "S0033589423000236sup001.xlsx"
    )
    climate_csv = (
        ROOT
        / "tom_snyder_datasets"
        / "quaternary_research_2023"
        / "S0033589423000236sup001_Supplemental_Material_1.csv"
    )
    cadb_xlsx = ROOT / "tom_snyder_datasets" / "cadb_andean_cranial_trauma" / "cranialtrauma.xlsx"
    cadb_trimmed_csv = (
        ROOT / "tom_snyder_datasets" / "cadb_andean_cranial_trauma" / "cranialtrauma_trimmed.csv"
    )
    plos_extent_xlsx = (
        ROOT
        / "tom_snyder_datasets"
        / "plos_satellite_survey_2024"
        / "journal.pone.0292272.s002.xlsx"
    )
    plos_extent_csv = (
        ROOT
        / "tom_snyder_datasets"
        / "plos_satellite_survey_2024"
        / "journal.pone.0292272.s002_data.3.csv"
    )
    plos_sites_xlsx = (
        ROOT
        / "tom_snyder_datasets"
        / "plos_satellite_survey_2024"
        / "journal.pone.0292272.s003.xlsx"
    )
    plos_sites_csv = (
        ROOT
        / "tom_snyder_datasets"
        / "plos_satellite_survey_2024"
        / "journal.pone.0292272.s003_surveydata.csv"
    )
    plos_features_xlsx = (
        ROOT
        / "tom_snyder_datasets"
        / "plos_satellite_survey_2024"
        / "journal.pone.0292272.s004.xlsx"
    )
    plos_features_csv = (
        ROOT
        / "tom_snyder_datasets"
        / "plos_satellite_survey_2024"
        / "journal.pone.0292272.s004_All_Recorded_Features.csv"
    )

    pnas_records = load_csv_table(pnas_csv)
    climate_records = load_sheet_table(climate_xlsx, header_row=1)
    cadb_records = load_sheet_table(cadb_xlsx, header_row=3)
    plos_extent_records = load_sheet_table(plos_extent_xlsx, header_row=3)
    plos_site_records = load_sheet_table(plos_sites_xlsx, header_row=6, aliases={"p11p": "p11"})
    plos_feature_records = load_sheet_table(plos_features_xlsx, header_row=4)

    datasets = [
        {
            "id": "pnas_violence_2024",
            "title": "PNAS violence synthesis",
            "subtitle": "Pre-Hispanic Andean sex, polity, and violence observations",
            "question": "How do political organization and sex reshape the odds of violent trauma?",
            "source_path": relative_path(pnas_csv),
            "records": pnas_records,
            "key_fields": [
                "site",
                "region",
                "environment",
                "time_period",
                "start_date",
                "end_date",
                "percent",
                "included",
            ],
            "notes": "CSV supporting dataset for the 2024 PNAS article.",
        },
        {
            "id": "climate_violence_2023",
            "title": "Climate and violence supplement",
            "subtitle": "Site-period trauma frequencies paired with precipitation and elevation",
            "question": "Where do drought, elevation, and trauma move together, and where do they decouple?",
            "source_path": relative_path(climate_csv),
            "records": climate_records,
            "key_fields": [
                "period",
                "midpoint",
                "mean_precipitation",
                "environment",
                "region",
                "site",
                "percent",
            ],
            "notes": "Backed by the article's supplemental spreadsheet and exposed locally as a cleaned CSV copy.",
        },
        {
            "id": "cadb_andean_cranial_trauma",
            "title": "Craniofacial trauma database",
            "subtitle": "Published-source appendix of Andean cranial trauma cases",
            "question": "What does the regional cranial trauma record look like before it is modeled into higher-level claims?",
            "source_path": relative_path(cadb_trimmed_csv),
            "records": cadb_records,
            "key_fields": [
                "recordid",
                "site_and_location",
                "longitude",
                "latitude",
                "region",
                "time_period",
                "start_date",
                "end_date",
            ],
            "notes": "The local trimmed CSV removes more than a million blank padding rows from the raw text export.",
        },
        {
            "id": "plos_satellite_extent_2024",
            "title": "Satellite survey extent",
            "subtitle": "Survey region polygons in UTM zone 19S",
            "question": "What did the experimental satellite survey actually cover on the ground?",
            "source_path": relative_path(plos_extent_csv),
            "records": plos_extent_records,
            "key_fields": ["survey_region", "easting", "northing"],
            "notes": "Local CSV conversion of the supplementary extent worksheet.",
        },
        {
            "id": "plos_satellite_sites_2024",
            "title": "Satellite survey site controls",
            "subtitle": "Known archaeological sites and participant detection flags",
            "question": "How often did participants recover known sites, and how uneven was detection across viewers?",
            "source_path": relative_path(plos_sites_csv),
            "records": plos_site_records,
            "key_fields": ["site", "earliest", "latest", "found", "p1", "p12"],
            "notes": "Local CSV conversion of the known-site worksheet, including per-participant detection flags.",
        },
        {
            "id": "plos_satellite_features_2024",
            "title": "Satellite survey feature marks",
            "subtitle": "All participant-recorded satellite features",
            "question": "How much labor sat behind the low-cost survey workflow, and how noisy were participants' marks?",
            "source_path": relative_path(plos_features_csv),
            "records": plos_feature_records,
            "key_fields": ["participant", "easting", "northing"],
            "notes": "Local CSV conversion of the feature-mark worksheet.",
        },
    ]

    for dataset in datasets:
        dataset["record_count"] = len(dataset["records"])
        dataset["field_count"] = len([key for key in dataset["records"][0] if not key.startswith("_")])

    included_pnas = [record for record in pnas_records if record.get("included") == "included"]

    violence_atlas: list[dict[str, Any]] = []
    for record in included_pnas:
        longitude = as_float(record.get("longitude"))
        latitude = as_float(record.get("latitude"))
        if longitude is None or latitude is None:
            continue
        trauma_rate = as_float(record.get("percent"))
        if trauma_rate is None:
            adults_injured = as_float(record.get("adults_injured"))
            adult_total = as_float(record.get("n_adults"))
            if adults_injured is not None and adult_total:
                trauma_rate = adults_injured / adult_total * 100
        violence_atlas.append(
            {
                "id": f"pnas-{record.get('recordid')}",
                "dataset": "PNAS 2024",
                "site": record.get("site"),
                "longitude": longitude,
                "latitude": latitude,
                "region": record.get("region"),
                "environment": record.get("environment"),
                "period": record.get("time_period"),
                "start": as_int(record.get("start_date")),
                "end": as_int(record.get("end_date")),
                "sample": as_int(record.get("n_adults")),
                "trauma_rate": trauma_rate,
            }
        )

    for record in cadb_records:
        longitude = as_float(first_present(record, "longitude"))
        latitude = as_float(first_present(record, "latitude"))
        if longitude is None or latitude is None:
            continue
        adults_injured = as_float(first_present(record, "adults_injured"))
        adult_total = as_float(first_present(record, "n_adults"))
        trauma_rate = adults_injured / adult_total * 100 if adults_injured is not None and adult_total else None
        violence_atlas.append(
            {
                "id": f"cadb-{record.get('recordid')}",
                "dataset": "CADB appendix",
                "site": first_present(record, "site_and_location", "site"),
                "longitude": longitude,
                "latitude": latitude,
                "region": first_present(record, "region"),
                "environment": None,
                "period": first_present(record, "time_period"),
                "start": as_int(first_present(record, "start_date")),
                "end": as_int(first_present(record, "end_date")),
                "sample": as_int(first_present(record, "n_adults")),
                "trauma_rate": trauma_rate,
            }
        )

    climate_points = sort_points_by(
        "midpoint",
        [
            {
                "period": record.get("period"),
                "dates": record.get("dates"),
                "midpoint": as_int(record.get("midpoint")),
                "precipitation": as_float(record.get("mean_precipitation")),
                "trauma_rate": as_float(record.get("percent")),
                "environment": record.get("environment"),
                "region": record.get("region"),
                "site": record.get("site"),
                "affiliation": record.get("affiliation"),
            }
            for record in climate_records
            if as_int(record.get("midpoint")) is not None and as_float(record.get("percent")) is not None
        ],
    )

    survey_extent = [
        {
            "region": as_int(record.get("survey_region")),
            "easting": as_float(record.get("easting")),
            "northing": as_float(record.get("northing")),
        }
        for record in plos_extent_records
        if as_float(record.get("easting")) is not None and as_float(record.get("northing")) is not None
    ]

    participant_feature_counts = Counter(as_int(record.get("participant")) for record in plos_feature_records)
    participant_summaries: list[dict[str, Any]] = []
    for participant in range(1, 13):
        participant_key = f"p{participant}"
        confirmed = sum(as_int(record.get(participant_key)) or 0 for record in plos_site_records)
        found_any = sum(as_int(record.get("found")) or 0 for record in plos_site_records)
        feature_marks = participant_feature_counts.get(participant, 0)
        participant_summaries.append(
            {
                "participant": participant,
                "confirmed_sites": confirmed,
                "feature_marks": feature_marks,
                "conversion_rate": round(confirmed / feature_marks, 4) if feature_marks else None,
                "share_of_known_detections": round(confirmed / found_any, 4) if found_any else None,
            }
        )

    survey_summary = {
        "known_sites": len(plos_site_records),
        "sites_found_by_any_participant": sum(as_int(record.get("found")) or 0 for record in plos_site_records),
        "total_feature_marks": len(plos_feature_records),
        "participants": len(participant_summaries),
    }

    works = [
        {
            "id": "teaching_3d_models_2019",
            "year": 2019,
            "title": "The limited efficacy of 3D models for teaching students sex estimations based on cranial traits: A case for investment in osteology teaching labs",
            "short_title": "3D models and osteology teaching",
            "format": "Peer-reviewed article",
            "confidence": "Title from CV",
            "themes": ["methods", "pedagogy", "osteology"],
            "theses": ["validated_methods", "embodied_archive"],
            "key_message": "Treats new visualization technology as something to be tested rather than celebrated by default.",
            "source_paths": ["other/Snyder_CV.txt"],
        },
        {
            "id": "childhood_diet_wari_2019",
            "year": 2019,
            "title": "Reconstructing childhood diet in the aftermath of Wari Imperial Decline: Stable Carbon Isotope Analysis of Human Dentition from Huari-Monqachayoq-Solano, Peru",
            "short_title": "Childhood diet after Wari decline",
            "format": "Honors thesis and conference poster",
            "confidence": "Title from CV",
            "themes": ["diet", "isotopes", "imperial decline"],
            "theses": ["embodied_archive", "uneven_buffering"],
            "key_message": "Extends the corpus beyond violence by asking how political disruption is embodied in childhood diet.",
            "source_paths": ["other/Snyder_CV.txt"],
        },
        {
            "id": "restricted_mobility_2021",
            "year": 2021,
            "title": "Strontium and Oxygen Isotope Analysis Indicates Restricted Mobility Among Early Foragers in the Highland Andes",
            "short_title": "Restricted mobility among early foragers",
            "format": "Podium presentation",
            "confidence": "Title from CV",
            "themes": ["mobility", "isotopes", "foragers"],
            "theses": ["embodied_archive", "climate_and_contingency"],
            "key_message": "Uses isotopes to frame mobility as another bodily trace of adaptation and constraint.",
            "source_paths": ["other/Snyder_CV.txt"],
        },
        {
            "id": "inka_south_coast_2022",
            "year": 2022,
            "title": "Inka on the South Coast: An osteobiographical analysis of an early imperial encounter",
            "short_title": "Inka on the South Coast",
            "format": "Poster presentation",
            "confidence": "Title from CV",
            "themes": ["osteobiography", "empire", "encounter"],
            "theses": ["embodied_archive", "uneven_buffering"],
            "key_message": "Brings imperial encounter down to the scale of individual lives and biographies.",
            "source_paths": ["other/Snyder_CV.txt"],
        },
        {
            "id": "climate_change_violence_2023",
            "year": 2023,
            "title": "Climate change intensified violence in the south-central Andean highlands from 1.5 to 0.5 ka",
            "short_title": "Climate change intensified violence",
            "format": "Peer-reviewed article",
            "confidence": "Full text available",
            "themes": ["violence", "climate", "bioarchaeology"],
            "theses": ["climate_and_contingency", "uneven_buffering", "embodied_archive"],
            "key_message": "Argues that drought increased violence in the highlands, but not uniformly across the elevational gradient.",
            "source_paths": [
                "papers/Snyder_Haas_2023_Quaternary_Research_Climate_Violence.pdf",
                "papers/Snyder_Haas_2023_Quaternary_Research_Climate_Violence.txt",
                "tom_snyder_datasets/quaternary_research_2023/S0033589423000236sup001_Supplemental_Material_1.csv",
                "tom_snyder_datasets/quaternary_research_2023/S0033589423000236sup002.txt",
            ],
        },
        {
            "id": "satellite_survey_2024",
            "year": 2024,
            "title": "Unstructured satellite survey detects up to 20% of archaeological sites in coastal valleys of southern Peru",
            "short_title": "Unstructured satellite survey",
            "format": "Peer-reviewed article",
            "confidence": "Full text available",
            "themes": ["remote sensing", "survey", "methods"],
            "theses": ["calibrated_remote_sensing", "validated_methods"],
            "key_message": "Treats remote sensing as scalable infrastructure, but only once detection bias is measured against ground truth.",
            "source_paths": [
                "papers/Snyder_Haas_2024_PLoS_ONE_Satellite_Survey.pdf",
                "papers/Snyder_Haas_2024_PLoS_ONE_Satellite_Survey.txt",
                "tom_snyder_datasets/plos_satellite_survey_2024/journal.pone.0292272.s001.txt",
                "tom_snyder_datasets/plos_satellite_survey_2024/journal.pone.0292272.s002_data.3.csv",
                "tom_snyder_datasets/plos_satellite_survey_2024/journal.pone.0292272.s003_surveydata.csv",
                "tom_snyder_datasets/plos_satellite_survey_2024/journal.pone.0292272.s004_All_Recorded_Features.csv",
            ],
        },
        {
            "id": "political_organization_gender_2024",
            "year": 2024,
            "title": "Political organization and gender predict violence in the Andean archaeological record",
            "short_title": "Political organization and gender",
            "format": "Peer-reviewed article",
            "confidence": "Full text available",
            "themes": ["violence", "gender", "political organization"],
            "theses": ["uneven_buffering", "embodied_archive"],
            "key_message": "Shows that political centralization does not suppress violence evenly; its strongest pacifying effect is sex-specific.",
            "source_paths": [
                "papers/Snyder_Arkush_2024_PNAS_Violence.pdf",
                "tom_snyder_datasets/pnas_violence_2024/pnas.2410078121.sd01.csv",
                "tom_snyder_datasets/pnas_violence_2024/pnas.2410078121.sd02.txt",
                "tom_snyder_datasets/pnas_violence_2024/pnas.2410078121.sd03.txt",
            ],
        },
    ]

    theses = [
        {
            "id": "embodied_archive",
            "title": "The body is the archive",
            "deck": "Snyder's corpus repeatedly turns bone, dentition, and isotopes into records of political, ecological, and interpersonal life.",
            "body": (
                "Across trauma studies, isotope projects, and osteobiographical work, the core move is the same: "
                "large systems become legible when they are traced through embodied evidence. "
                "The scale changes, but the analytic wager does not."
            ),
            "work_ids": [
                "childhood_diet_wari_2019",
                "restricted_mobility_2021",
                "inka_south_coast_2022",
                "climate_change_violence_2023",
                "political_organization_gender_2024",
                "teaching_3d_models_2019",
            ],
            "evidence": [
                "Violence is measured through cranial trauma rather than only through texts or settlement destruction.",
                "Diet and mobility projects expand the archive from injury to nourishment and movement.",
                "Teaching-method work treats anatomical interpretation itself as a research problem.",
            ],
        },
        {
            "id": "uneven_buffering",
            "title": "Institutions buffer risk unevenly",
            "deck": "States and large political formations matter, but their protections are not distributed symmetrically.",
            "body": (
                "The corpus resists simple civilizing narratives. Political scale can dampen some forms of lethal violence, "
                "yet the effect varies by sex, ecology, and position within larger organizing systems."
            ),
            "work_ids": [
                "childhood_diet_wari_2019",
                "inka_south_coast_2022",
                "climate_change_violence_2023",
                "political_organization_gender_2024",
            ],
            "evidence": [
                "The PNAS study finds lower odds of potentially lethal trauma for females in states, but not for males.",
                "Climate work ties violence to the failure of rain-fed economies and dissolving polities rather than to drought alone.",
                "Diet and encounter projects push the question from polity-wide averages to lived consequences.",
            ],
        },
        {
            "id": "climate_and_contingency",
            "title": "Climate only matters through local contingency",
            "deck": "Environmental stress is powerful, but only when filtered through elevation, economy, and sociopolitical form.",
            "body": (
                "Rather than treating climate as a universal driver, Snyder's work makes ecological effect conditional. "
                "Highland drought intensifies violence because subsistence and political buffering differ there from the coast and midlands."
            ),
            "work_ids": [
                "restricted_mobility_2021",
                "climate_change_violence_2023",
            ],
            "evidence": [
                "The 2023 study detects strong drought-violence coupling in the highlands but not in coastal or mid-elevation populations.",
                "Mobility research suggests that environmental settings can constrain or enable movement strategies long before conflict is modeled directly.",
            ],
        },
        {
            "id": "calibrated_remote_sensing",
            "title": "Remote sensing must be calibrated",
            "deck": "Cheap imagery is useful only when its blind spots are measured against known archaeology.",
            "body": (
                "The satellite survey project is methodologically modest in a productive way. "
                "It does not claim that imagery sees everything; it quantifies what informal survey can and cannot recover, "
                "then turns that bias into a usable correction."
            ),
            "work_ids": ["satellite_survey_2024"],
            "evidence": [
                "Average unstructured detection is 9.3% of known sites, with experienced participants reaching roughly 20%.",
                "The project proposes a baseline for evaluating future AI detection workflows rather than replacing archaeological judgment.",
                "Participant-level detections and feature marks expose the labor and noise behind low-cost survey.",
            ],
        },
        {
            "id": "validated_methods",
            "title": "Methodological convenience is not enough",
            "deck": "New tools appear throughout the corpus, but they are tested, not fetishized.",
            "body": (
                "From 3D teaching models to satellite survey and AI baselines, the recurring principle is empirical validation. "
                "A method earns a place only when its yield, bias, or pedagogical value is demonstrated."
            ),
            "work_ids": ["teaching_3d_models_2019", "satellite_survey_2024"],
            "evidence": [
                "The 2019 article makes a direct case for investing in physical osteology labs rather than assuming digital substitution works.",
                "The 2024 survey article provides empirical detection rates that can discipline more speculative remote-sensing claims.",
            ],
        },
    ]

    table_views = [
        {
            "id": "violence_sites",
            "label": "Violence Sites",
            "description": "Included PNAS observations joined with the CADB cranial-trauma appendix.",
            "columns": ["dataset", "site", "region", "period", "trauma_rate", "sample"],
            "rows": [
                {
                    "dataset": point["dataset"],
                    "site": point["site"],
                    "region": point["region"],
                    "period": point["period"],
                    "trauma_rate": round(point["trauma_rate"], 1) if point["trauma_rate"] is not None else None,
                    "sample": point["sample"],
                }
                for point in violence_atlas
            ],
        },
        {
            "id": "climate_supplement",
            "label": "Climate Supplement",
            "description": "Site-period trauma frequencies and precipitation measurements from the 2023 article.",
            "columns": ["period", "midpoint", "precipitation", "trauma_rate", "environment", "region"],
            "rows": [
                {
                    "period": point["period"],
                    "midpoint": point["midpoint"],
                    "precipitation": point["precipitation"],
                    "trauma_rate": point["trauma_rate"],
                    "environment": point["environment"],
                    "region": point["region"],
                }
                for point in climate_points
            ],
        },
        {
            "id": "survey_participants",
            "label": "Survey Participants",
            "description": "Participant-level detections and mark counts from the PLOS satellite experiment.",
            "columns": ["participant", "confirmed_sites", "feature_marks", "conversion_rate"],
            "rows": participant_summaries,
        },
        {
            "id": "corpus_works",
            "label": "Corpus Works",
            "description": "Narrative corpus inventory synthesized from the CV and available papers.",
            "columns": ["year", "short_title", "format", "confidence", "key_message"],
            "rows": works,
        },
    ]

    hero_stats = [
        {"label": "Corpus span", "value": "2019-2024", "note": "Named works present in the local corpus."},
        {"label": "Research projects", "value": clean_number(len(works)), "note": "Publications, thesis work, and conference research."},
        {"label": "Tabular datasets", "value": clean_number(len(datasets)), "note": "Structured evidence layers available locally."},
        {"label": "Adult observations", "value": "8,607", "note": "From the 2024 PNAS violence synthesis."},
        {"label": "Crania in climate model", "value": "2,753", "note": "From the 2023 climate-violence article."},
        {"label": "Ground-control sites", "value": "546", "note": "Known sites in the 2024 satellite survey experiment."},
    ]

    source_notes = [
        {
            "label": "Local full-text anchors",
            "detail": "2023 Quaternary Research, 2024 PLOS ONE, and 2024 PNAS papers are available in full locally and drive the strongest claims on the site.",
        },
        {
            "label": "CV-derived projects",
            "detail": "Diet, mobility, osteobiography, and 3D-teaching sections rely on titles and project descriptions from the local CV, so they are framed as thematic extensions rather than abstract-level summaries.",
        },
        {
            "label": "Dataset provenance",
            "detail": "All charts and tables are generated from the local supplement files in this folder, including PNAS, PLOS, Quaternary Research, and CADB materials.",
        },
        {
            "label": "CADB cleanup",
            "detail": "The Pitt CADB raw text export is preserved locally, but the dashboard points to a trimmed CSV because the raw file is padded with blank rows after the real 144 records.",
        },
    ]

    payload = {
        "meta": {
            "title": "Thomas J. Snyder Research Atlas",
            "subtitle": "A narrative and data-driven reading of the corpus through climate, conflict, method, and embodiment.",
            "build_source": "scripts/build_research_site_data.py",
        },
        "overview": {
            "title": "Climate, Conflict, and the Human Body",
            "dek": (
                "A Tufte-style reading room for Thomas J. Snyder's research: the Andes as a laboratory for asking "
                "how climate stress, political organization, and bodily evidence interact."
            ),
            "lede": (
                "Taken together, the corpus argues that violence, diet, mobility, and archaeological visibility are never single-cause phenomena. "
                "They emerge through the interaction of ecology, political scale, and the embodied residues people leave behind."
            ),
        },
        "hero_stats": hero_stats,
        "theses": theses,
        "works": works,
        "datasets": build_dataset_catalog(datasets),
        "visuals": {
            "violence_atlas": violence_atlas,
            "climate_points": climate_points,
            "survey_extent": survey_extent,
            "survey_participants": participant_summaries,
            "survey_summary": survey_summary,
        },
        "table_views": table_views,
        "source_notes": source_notes,
        "source_files": sorted(
            {
                path
                for work in works
                for path in work["source_paths"]
            }
        ),
    }
    return payload


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    payload = build_site_payload()
    json_output_path = DATA_DIR / "site-data.json"
    js_output_path = DATA_DIR / "site-data.js"
    serialized = json.dumps(payload, indent=2, ensure_ascii=True)
    json_output_path.write_text(serialized + "\n")
    js_output_path.write_text(f"window.__SITE_DATA__ = {serialized};\n")
    print(f"Wrote {json_output_path.relative_to(ROOT)}")
    print(f"Wrote {js_output_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
