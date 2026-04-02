#!/usr/bin/env python3

from __future__ import annotations

import csv
import re
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Iterable
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DERIVED_ROOT = ROOT / "derived_datasets"


def relpath(path: Path | None) -> str:
    if path is None:
        return ""
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def trim_row(values: Iterable[object]) -> list[object]:
    row = list(values)
    while row and row[-1] is None:
        row.pop()
    return row


def cell_text(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def local_name(tag: str) -> str:
    return tag.split("}", 1)[-1]


def column_index(reference: str) -> int:
    index = 0
    for char in reference:
        if not char.isalpha():
            break
        index = index * 26 + (ord(char.upper()) - 64)
    return index


def iter_first_sheet_rows(path: Path, stop_after_row: int | None = None):
    with zipfile.ZipFile(path) as archive:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for shared_item in [node for node in root.iter() if local_name(node.tag) == "si"]:
                text = "".join(node.text or "" for node in shared_item.iter() if local_name(node.tag) == "t")
                shared_strings.append(text)

        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        rel_map = {node.attrib["Id"]: node.attrib["Target"] for node in rels.iter() if local_name(node.tag) == "Relationship"}

        first_sheet = next(node for node in workbook.iter() if local_name(node.tag) == "sheet")
        rel_id = (
            first_sheet.attrib.get("{http://purl.oclc.org/ooxml/officeDocument/relationships}id")
            or first_sheet.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        )
        sheet_target = rel_map[rel_id]
        if not sheet_target.startswith("xl/"):
            sheet_target = "xl/" + sheet_target.lstrip("/")

        sheet_root = ET.fromstring(archive.read(sheet_target))
        for row in (node for node in sheet_root.iter() if local_name(node.tag) == "row"):
            row_number = int(row.attrib.get("r", "0"))
            max_col = 0
            cells: dict[int, object] = {}
            for cell in (node for node in row if local_name(node.tag) == "c"):
                ref = cell.attrib.get("r", "")
                col_idx = column_index(ref) if ref else max_col + 1
                max_col = max(max_col, col_idx)
                value_node = next((node for node in cell if local_name(node.tag) == "v"), None)
                cell_type = cell.attrib.get("t")
                value: object
                if cell_type == "s" and value_node is not None:
                    value = shared_strings[int(value_node.text)]
                elif cell_type == "inlineStr":
                    value = "".join(node.text or "" for node in cell.iter() if local_name(node.tag) == "t")
                else:
                    value = value_node.text if value_node is not None else ""
                cells[col_idx] = value
            dense = [cells.get(index, "") for index in range(1, max_col + 1)]
            yield row_number, dense
            if stop_after_row is not None and row_number >= stop_after_row:
                return


def header_from_xlsx(path: Path, header_row: int) -> list[str]:
    for row_number, row in iter_first_sheet_rows(path, stop_after_row=header_row):
        if row_number == header_row:
            return [cell_text(value) for value in trim_row(row)]
    raise ValueError(f"Header row {header_row} not found in {path}")


def xlsx_to_csv(path: Path, output_path: Path, header_row: int, first_data_row: int) -> tuple[int, int]:
    ensure_parent(output_path)
    header: list[str] | None = None
    row_count = 0

    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        for index, row in iter_first_sheet_rows(path):
            values = trim_row(row)
            if index == header_row:
                header = [cell_text(value) for value in values]
                writer.writerow(header)
                continue
            if index < first_data_row:
                continue
            if not any(value not in (None, "") for value in values):
                continue
            if header is not None:
                if len(values) < len(header):
                    values = values + [""] * (len(header) - len(values))
                else:
                    values = values[: len(header)]
            writer.writerow(["" if value is None else value for value in values])
            row_count += 1

    return row_count, len(header or [])


def docx_to_text(path: Path, output_path: Path) -> tuple[int, int]:
    ensure_parent(output_path)
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))

    paragraphs: list[str] = []
    for paragraph in root.findall(".//w:p", namespace):
        text = "".join(node.text or "" for node in paragraph.findall(".//w:t", namespace))
        paragraphs.append(text.rstrip())

    collapsed: list[str] = []
    blank_run = 0
    for line in paragraphs:
        if line:
            blank_run = 0
            collapsed.append(line)
            continue
        blank_run += 1
        if blank_run <= 2:
            collapsed.append("")

    output_path.write_text("\n".join(collapsed).strip() + "\n", encoding="utf-8")
    nonempty = sum(1 for line in collapsed if line)
    return nonempty, 1


def read_text_lines(path: Path) -> list[str]:
    for encoding in ("utf-8", "latin-1"):
        try:
            return path.read_text(encoding=encoding).splitlines()
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("utf-8", b"", 0, 1, f"Unable to decode {path}")


def copy_csv_without_header(path: Path, output_path: Path, header: list[str]) -> tuple[int, int]:
    ensure_parent(output_path)
    lines = read_text_lines(path)
    row_count = 0

    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        for row in csv.reader(lines):
            if not row:
                continue
            if len(row) < len(header):
                row = row + [""] * (len(header) - len(row))
            else:
                row = row[: len(header)]
            writer.writerow(row)
            row_count += 1

    return row_count, len(header)


def whitespace_table_to_csv(path: Path, output_path: Path, columns: list[str]) -> tuple[int, int]:
    ensure_parent(output_path)
    lines = read_text_lines(path)
    in_data = False
    row_count = 0

    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        for line in lines:
            if line.strip() == "DATA:":
                in_data = True
                continue
            if not in_data:
                continue
            if not re.match(r"^\s*\d{3,4}\s+", line):
                continue
            parts = re.split(r"\s+", line.strip())
            if len(parts) < len(columns):
                continue
            writer.writerow(parts[: len(columns)])
            row_count += 1

    return row_count, len(columns)


def write_csv_rows(path: Path, columns: list[str], rows: list[dict[str, object]]) -> tuple[int, int]:
    ensure_parent(path)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows), len(columns)


def write_inventory(inventory: list[dict[str, object]]) -> None:
    inventory_csv = DERIVED_ROOT / "dataset_inventory.csv"
    ensure_parent(inventory_csv)
    columns = [
        "paper_key",
        "paper_title",
        "asset_name",
        "asset_type",
        "status",
        "raw_local_paths",
        "derived_local_path",
        "source_url",
        "rows",
        "columns",
        "notes",
    ]
    with inventory_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(inventory)

    grouped: dict[str, list[dict[str, object]]] = defaultdict(list)
    titles: dict[str, str] = {}
    for row in inventory:
        grouped[str(row["paper_key"])].append(row)
        titles[str(row["paper_key"])] = str(row["paper_title"])

    markdown_lines = [
        "# Dataset Inventory",
        "",
        "Derived files were generated from locally available supplements and raw text data.",
        "",
        "Figure review summary:",
        "- PLOS ONE 2024 figures were not digitized because the source tables and coordinate files are available directly in the supplements.",
        "- Quaternary Research 2023 figures were not digitized because the source trauma table, code supplement, and Quelccaya NOAA climate series were recovered directly.",
        "- PNAS 2024 supplement URLs were identified, but local download is still blocked by the PMC proof-of-work gate.",
        "",
    ]

    for paper_key in sorted(grouped):
        markdown_lines.append(f"## {titles[paper_key]}")
        markdown_lines.append("")
        markdown_lines.append("| Asset | Type | Status | Derived file | Source | Notes |")
        markdown_lines.append("| --- | --- | --- | --- | --- | --- |")
        for row in grouped[paper_key]:
            derived = str(row["derived_local_path"]) or "-"
            source = str(row["source_url"]) or "-"
            notes = str(row["notes"]) or "-"
            markdown_lines.append(
                f"| {row['asset_name']} | {row['asset_type']} | {row['status']} | `{derived}` | {source} | {notes} |"
            )
        markdown_lines.append("")

    (DERIVED_ROOT / "dataset_inventory.md").write_text("\n".join(markdown_lines), encoding="utf-8")


def main() -> None:
    DERIVED_ROOT.mkdir(parents=True, exist_ok=True)
    inventory: list[dict[str, object]] = []

    def add_inventory(
        *,
        paper_key: str,
        paper_title: str,
        asset_name: str,
        asset_type: str,
        status: str,
        raw_paths: list[Path] | None,
        derived_path: Path | None,
        source_url: str,
        rows: int | str,
        columns: int | str,
        notes: str,
    ) -> None:
        inventory.append(
            {
                "paper_key": paper_key,
                "paper_title": paper_title,
                "asset_name": asset_name,
                "asset_type": asset_type,
                "status": status,
                "raw_local_paths": ";".join(relpath(path) for path in (raw_paths or [])),
                "derived_local_path": relpath(derived_path),
                "source_url": source_url,
                "rows": rows,
                "columns": columns,
                "notes": notes,
            }
        )

    plos_title = "Snyder & Haas 2024 PLOS ONE"
    plos_s1 = ROOT / "datasets" / "S1_R_code.docx"
    plos_s2 = ROOT / "datasets" / "S2_survey_area_extent.xlsx"
    plos_s3 = ROOT / "datasets" / "S3_archaeological_sites.xlsx"
    plos_s4 = ROOT / "datasets" / "S4_participant_results.xlsx"

    plos_out = DERIVED_ROOT / "plos_satellite_survey_2024"
    rows, cols = docx_to_text(plos_s1, plos_out / "satellite_survey_analysis_script.txt")
    add_inventory(
        paper_key="plos_satellite_survey_2024",
        paper_title=plos_title,
        asset_name="analysis_script",
        asset_type="code_text",
        status="derived",
        raw_paths=[plos_s1],
        derived_path=plos_out / "satellite_survey_analysis_script.txt",
        source_url="https://doi.org/10.1371/journal.pone.0292272.s001",
        rows=rows,
        columns=cols,
        notes="Extracted plain text from the DOCX supplement.",
    )

    rows, cols = xlsx_to_csv(plos_s2, plos_out / "survey_area_extent.csv", header_row=3, first_data_row=4)
    add_inventory(
        paper_key="plos_satellite_survey_2024",
        paper_title=plos_title,
        asset_name="survey_area_extent",
        asset_type="tabular_csv",
        status="derived",
        raw_paths=[plos_s2],
        derived_path=plos_out / "survey_area_extent.csv",
        source_url="https://doi.org/10.1371/journal.pone.0292272.s002",
        rows=rows,
        columns=cols,
        notes="Coordinate-system note omitted from CSV header rows; raw values preserved.",
    )

    rows, cols = xlsx_to_csv(plos_s3, plos_out / "archaeological_sites.csv", header_row=6, first_data_row=7)
    add_inventory(
        paper_key="plos_satellite_survey_2024",
        paper_title=plos_title,
        asset_name="archaeological_sites",
        asset_type="tabular_csv",
        status="derived",
        raw_paths=[plos_s3],
        derived_path=plos_out / "archaeological_sites.csv",
        source_url="https://doi.org/10.1371/journal.pone.0292272.s003",
        rows=rows,
        columns=cols,
        notes="Northing values appear malformed in the publisher workbook; exported verbatim rather than guessed.",
    )

    rows, cols = xlsx_to_csv(plos_s4, plos_out / "participant_results.csv", header_row=4, first_data_row=5)
    add_inventory(
        paper_key="plos_satellite_survey_2024",
        paper_title=plos_title,
        asset_name="participant_results",
        asset_type="tabular_csv",
        status="derived",
        raw_paths=[plos_s4],
        derived_path=plos_out / "participant_results.csv",
        source_url="https://doi.org/10.1371/journal.pone.0292272.s004",
        rows=rows,
        columns=cols,
        notes="Northing values are preserved exactly as stored in the supplement, despite inconsistency with the workbook note.",
    )

    quaternary_title = "Snyder & Haas 2023 Quaternary Research"
    qua_sup1 = ROOT / "datasets" / "quaternary_2023" / "S0033589423000236sup001.xlsx"
    qua_sup2 = ROOT / "datasets" / "quaternary_2023" / "S0033589423000236sup002.docx"
    quelccaya_dir = ROOT / "datasets" / "quaternary_2023" / "quelccaya_noaa"
    qua_out = DERIVED_ROOT / "quaternary_2023"

    rows, cols = xlsx_to_csv(qua_sup1, qua_out / "cranial_trauma_by_site_period.csv", header_row=1, first_data_row=2)
    add_inventory(
        paper_key="quaternary_2023",
        paper_title=quaternary_title,
        asset_name="cranial_trauma_by_site_period",
        asset_type="tabular_csv",
        status="derived",
        raw_paths=[qua_sup1],
        derived_path=qua_out / "cranial_trauma_by_site_period.csv",
        source_url="https://static.cambridge.org/content/id/urn:cambridge.org:id:article:S0033589423000236/resource/name/S0033589423000236sup001.xlsx",
        rows=rows,
        columns=cols,
        notes="Direct CSV export of the Cambridge data supplement.",
    )

    rows, cols = docx_to_text(qua_sup2, qua_out / "climate_change_and_violence_script.txt")
    add_inventory(
        paper_key="quaternary_2023",
        paper_title=quaternary_title,
        asset_name="analysis_script",
        asset_type="code_text",
        status="derived",
        raw_paths=[qua_sup2],
        derived_path=qua_out / "climate_change_and_violence_script.txt",
        source_url="https://static.cambridge.org/content/id/urn:cambridge.org:id:article:S0033589423000236/resource/name/S0033589423000236sup002.docx",
        rows=rows,
        columns=cols,
        notes="Extracted plain text from the DOCX code supplement.",
    )

    rows, cols = whitespace_table_to_csv(
        quelccaya_dir / "q83summ.txt",
        qua_out / "quelccaya_summit_core.csv",
        [
            "year",
            "particles_0_63_0_80",
            "particles_gt_0_63",
            "particles_gt_1_59",
            "conductivity",
            "o18",
            "accumulation_m",
            "accumulation_std_dev_from_mean",
        ],
    )
    add_inventory(
        paper_key="quaternary_2023",
        paper_title=quaternary_title,
        asset_name="quelccaya_summit_core",
        asset_type="tabular_csv",
        status="derived",
        raw_paths=[quelccaya_dir / "q83summ.txt"],
        derived_path=qua_out / "quelccaya_summit_core.csv",
        source_url="https://doi.org/10.25921/sp6t-sy70",
        rows=rows,
        columns=cols,
        notes="Annual Quelccaya summit-core climate series used for the accumulation figure.",
    )

    rows, cols = whitespace_table_to_csv(
        quelccaya_dir / "q83cor1.txt",
        qua_out / "quelccaya_core1.csv",
        [
            "year",
            "particles_0_63_0_80",
            "particles_gt_0_63",
            "particles_gt_1_59",
            "conductivity",
            "o18",
            "accumulation_m",
            "accumulation_std_dev_from_mean",
        ],
    )
    add_inventory(
        paper_key="quaternary_2023",
        paper_title=quaternary_title,
        asset_name="quelccaya_core1",
        asset_type="tabular_csv",
        status="derived",
        raw_paths=[quelccaya_dir / "q83cor1.txt"],
        derived_path=qua_out / "quelccaya_core1.csv",
        source_url="https://doi.org/10.25921/sp6t-sy70",
        rows=rows,
        columns=cols,
        notes="Core 1 annual climate series from the same NOAA Quelccaya dataset.",
    )

    rows, cols = whitespace_table_to_csv(
        quelccaya_dir / "fieldcon.txt",
        qua_out / "quelccaya_field_conductivity.csv",
        ["year", "core_1_conductivity", "summit_core_conductivity"],
    )
    add_inventory(
        paper_key="quaternary_2023",
        paper_title=quaternary_title,
        asset_name="quelccaya_field_conductivity",
        asset_type="tabular_csv",
        status="derived",
        raw_paths=[quelccaya_dir / "fieldcon.txt"],
        derived_path=qua_out / "quelccaya_field_conductivity.csv",
        source_url="https://doi.org/10.25921/sp6t-sy70",
        rows=rows,
        columns=cols,
        notes="Field conductivity series from NOAA, exported from the raw text table.",
    )

    add_inventory(
        paper_key="quaternary_2023",
        paper_title=quaternary_title,
        asset_name="quelccaya_binary_workbook",
        asset_type="raw_binary",
        status="raw_only",
        raw_paths=[quelccaya_dir / "quelccaya1992.xls"],
        derived_path=None,
        source_url="https://doi.org/10.25921/sp6t-sy70",
        rows="",
        columns="",
        notes="Downloaded raw NOAA workbook retained as-is; text exports above are the normalized versions.",
    )

    cadb_title = "CADB Andean Cranial Trauma Compilation"
    cadb_txt = ROOT / "tom_snyder_datasets" / "cadb_andean_cranial_trauma" / "cranialtrauma.txt"
    cadb_xlsx = ROOT / "tom_snyder_datasets" / "cadb_andean_cranial_trauma" / "cranialtrauma.xlsx"
    cadb_out = DERIVED_ROOT / "cadb_andean_cranial_trauma"

    cadb_header = header_from_xlsx(cadb_xlsx, header_row=3)
    rows, cols = copy_csv_without_header(cadb_txt, cadb_out / "cranialtrauma.csv", cadb_header)
    add_inventory(
        paper_key="cadb_andean_cranial_trauma",
        paper_title=cadb_title,
        asset_name="cranialtrauma",
        asset_type="tabular_csv",
        status="derived",
        raw_paths=[cadb_txt, cadb_xlsx],
        derived_path=cadb_out / "cranialtrauma.csv",
        source_url="https://www.cadb.pitt.edu/arkush/cranialtrauma.xlsx",
        rows=rows,
        columns=cols,
        notes="Header recovered from the XLSX supplement and paired with the lighter-weight CSV-like text export.",
    )

    pnas_title = "Snyder & Arkush 2024 PNAS"
    pnas_out = DERIVED_ROOT / "pnas_violence_2024" / "pnas_2410078121_remote_assets.csv"
    rows, cols = write_csv_rows(
        pnas_out,
        ["asset_name", "asset_type", "status", "source_url", "notes"],
        [
            {
                "asset_name": "supplement_pdf",
                "asset_type": "pdf",
                "status": "link_only",
                "source_url": "https://pmc.ncbi.nlm.nih.gov/articles/instance/11536129/bin/pnas.2410078121.sapp.pdf",
                "notes": "Official PMC supplement PDF; local download still blocked by the PMC proof-of-work gate.",
            },
            {
                "asset_name": "dataset_s1",
                "asset_type": "csv",
                "status": "link_only",
                "source_url": "https://pmc.ncbi.nlm.nih.gov/articles/instance/11536129/bin/pnas.2410078121.sd01.csv",
                "notes": "Official PMC Dataset S1 URL; not yet downloaded locally.",
            },
            {
                "asset_name": "software_s1",
                "asset_type": "txt",
                "status": "link_only",
                "source_url": "https://pmc.ncbi.nlm.nih.gov/articles/instance/11536129/bin/pnas.2410078121.sd02.txt",
                "notes": "Official PMC Software S1 URL; not yet downloaded locally.",
            },
            {
                "asset_name": "software_s2",
                "asset_type": "txt",
                "status": "link_only",
                "source_url": "https://pmc.ncbi.nlm.nih.gov/articles/instance/11536129/bin/pnas.2410078121.sd03.txt",
                "notes": "Official PMC Software S2 URL; not yet downloaded locally.",
            },
        ],
    )
    add_inventory(
        paper_key="pnas_violence_2024",
        paper_title=pnas_title,
        asset_name="remote_asset_manifest",
        asset_type="manifest_csv",
        status="derived",
        raw_paths=[],
        derived_path=pnas_out,
        source_url="https://pmc.ncbi.nlm.nih.gov/articles/PMC11536129/",
        rows=rows,
        columns=cols,
        notes="Remote-only manifest for the PMC supplement assets that are still gated.",
    )
    add_inventory(
        paper_key="pnas_violence_2024",
        paper_title=pnas_title,
        asset_name="dataset_s1",
        asset_type="remote_csv",
        status="link_only",
        raw_paths=[],
        derived_path=None,
        source_url="https://pmc.ncbi.nlm.nih.gov/articles/instance/11536129/bin/pnas.2410078121.sd01.csv",
        rows="",
        columns="",
        notes="Identified from the official PMC article, but not downloaded locally yet.",
    )
    add_inventory(
        paper_key="pnas_violence_2024",
        paper_title=pnas_title,
        asset_name="software_s1",
        asset_type="remote_txt",
        status="link_only",
        raw_paths=[],
        derived_path=None,
        source_url="https://pmc.ncbi.nlm.nih.gov/articles/instance/11536129/bin/pnas.2410078121.sd02.txt",
        rows="",
        columns="",
        notes="Identified from the official PMC article, but not downloaded locally yet.",
    )
    add_inventory(
        paper_key="pnas_violence_2024",
        paper_title=pnas_title,
        asset_name="software_s2",
        asset_type="remote_txt",
        status="link_only",
        raw_paths=[],
        derived_path=None,
        source_url="https://pmc.ncbi.nlm.nih.gov/articles/instance/11536129/bin/pnas.2410078121.sd03.txt",
        rows="",
        columns="",
        notes="Identified from the official PMC article, but not downloaded locally yet.",
    )

    write_inventory(inventory)


if __name__ == "__main__":
    main()
