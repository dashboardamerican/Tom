#!/usr/bin/env python3

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from shapely.geometry import MultiPolygon, Polygon, mapping
from shapely.ops import unary_union

from build_research_site_data import ROOT, as_float, load_sheet_table


DATA_DIR = ROOT / "tom_snyder_datasets" / "plos_satellite_survey_2024"
OUTPUT_DIR = ROOT / "derived_datasets" / "plos_satellite_survey_2024"

S2_PATH = DATA_DIR / "journal.pone.0292272.s002.xlsx"
S4_PATH = DATA_DIR / "journal.pone.0292272.s004.xlsx"

AREA_METADATA = {
    "Lower Ilo": {
        "project": "Proyecto Colonias Costeras de Tiwanaku (Ilo Valley)",
        "survey_regions": [1],
        "paper_area_km2": 30,
        "paper_known_sites": 68,
        "color": "#e07a5f",
    },
    "Moquegua": {
        "project": "Moquegua Archaeological Survey Project",
        "survey_regions": [2],
        "paper_area_km2": 160,
        "paper_known_sites": 431,
        "color": "#3d405b",
    },
    "Sama": {
        "project": "Sama Archaeological Survey",
        "survey_regions": [3, 4, 5],
        "paper_area_km2": 7,
        "paper_known_sites": 47,
        "color": "#81b29a",
    },
}


def load_extent_polygons() -> dict[int, Polygon]:
    records = load_sheet_table(S2_PATH, header_row=3)
    points_by_region: dict[int, list[tuple[float, float]]] = {}
    for record in records:
        region = int(record["survey_region"])
        easting = as_float(record["easting"])
        northing = as_float(record["northing"])
        if easting is None or northing is None:
            continue
        points_by_region.setdefault(region, []).append((easting, northing))

    polygons: dict[int, Polygon] = {}
    for region, points in sorted(points_by_region.items()):
        polygon = Polygon(points)
        if not polygon.is_valid:
            polygon = polygon.buffer(0)
        polygons[region] = polygon
    return polygons


def load_participant_mark_counts() -> dict[str, int]:
    records = load_sheet_table(S4_PATH, header_row=4)
    counts = {name: 0 for name in AREA_METADATA}
    counts["Unassigned"] = 0

    for record in records:
        easting = as_float(record["easting"])
        if easting is None:
            counts["Unassigned"] += 1
            continue

        if 250000 <= easting < 271000:
            counts["Lower Ilo"] += 1
        elif 284000 <= easting < 301000:
            counts["Moquegua"] += 1
        elif 339000 <= easting < 345000 or 98000 <= easting < 120000:
            counts["Sama"] += 1
        else:
            counts["Unassigned"] += 1

    return counts


def build_area_geometries(region_polygons: dict[int, Polygon]) -> dict[str, Polygon | MultiPolygon]:
    area_geometries: dict[str, Polygon | MultiPolygon] = {}
    for area_name, metadata in AREA_METADATA.items():
        geometry = unary_union([region_polygons[region] for region in metadata["survey_regions"]])
        area_geometries[area_name] = geometry
    return area_geometries


def geometry_parts(geometry: Polygon | MultiPolygon) -> list[Polygon]:
    if isinstance(geometry, Polygon):
        return [geometry]
    return list(geometry.geoms)


def write_summary_csv(
    area_geometries: dict[str, Polygon | MultiPolygon],
    participant_counts: dict[str, int],
) -> Path:
    out_path = OUTPUT_DIR / "survey_area_summary.csv"
    with out_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "area_name",
                "project",
                "survey_regions",
                "paper_area_km2",
                "paper_known_sites",
                "participant_marks_s4",
                "digitized_area_km2",
            ],
        )
        writer.writeheader()
        for area_name, metadata in AREA_METADATA.items():
            geometry = area_geometries[area_name]
            writer.writerow(
                {
                    "area_name": area_name,
                    "project": metadata["project"],
                    "survey_regions": ",".join(str(region) for region in metadata["survey_regions"]),
                    "paper_area_km2": metadata["paper_area_km2"],
                    "paper_known_sites": metadata["paper_known_sites"],
                    "participant_marks_s4": participant_counts.get(area_name, 0),
                    "digitized_area_km2": round(geometry.area / 1_000_000, 2),
                }
            )
    return out_path


def write_geojson(
    area_geometries: dict[str, Polygon | MultiPolygon],
    participant_counts: dict[str, int],
) -> Path:
    features = []
    for area_name, metadata in AREA_METADATA.items():
        geometry = area_geometries[area_name]
        features.append(
            {
                "type": "Feature",
                "properties": {
                    "area_name": area_name,
                    "project": metadata["project"],
                    "survey_regions": metadata["survey_regions"],
                    "paper_area_km2": metadata["paper_area_km2"],
                    "paper_known_sites": metadata["paper_known_sites"],
                    "participant_marks_s4": participant_counts.get(area_name, 0),
                    "crs_note": "WGS 84 / UTM zone 19S (EPSG:32719)",
                },
                "geometry": mapping(geometry),
            }
        )

    out_path = OUTPUT_DIR / "survey_area_polygons.geojson"
    payload = {"type": "FeatureCollection", "features": features}
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return out_path


def axis_number_formatter(value: float, _: int) -> str:
    return f"{int(round(value)):,}"


def build_label(area_name: str, participant_counts: dict[str, int]) -> str:
    metadata = AREA_METADATA[area_name]
    return (
        f"{area_name}\n"
        f"{metadata['paper_area_km2']} km^2 | {metadata['paper_known_sites']} known sites\n"
        f"{participant_counts.get(area_name, 0)} participant marks"
    )


def plot_map(
    area_geometries: dict[str, Polygon | MultiPolygon],
    participant_counts: dict[str, int],
) -> tuple[Path, Path]:
    figure, axis = plt.subplots(figsize=(11, 8.5))

    all_bounds = []
    for area_name, metadata in AREA_METADATA.items():
        geometry = area_geometries[area_name]
        color = metadata["color"]

        for part in geometry_parts(geometry):
            x_coords, y_coords = part.exterior.xy
            axis.fill(
                x_coords,
                y_coords,
                facecolor=color,
                alpha=0.75,
                edgecolor="#1f2430",
                linewidth=1.2,
            )

        label_point = geometry.representative_point()
        axis.text(
            label_point.x,
            label_point.y,
            build_label(area_name, participant_counts),
            ha="center",
            va="center",
            fontsize=11,
            color="#101418",
            bbox={"boxstyle": "round,pad=0.45", "facecolor": "white", "edgecolor": "#d0d6dc", "alpha": 0.92},
        )
        all_bounds.append(geometry.bounds)

    min_x = min(bounds[0] for bounds in all_bounds)
    min_y = min(bounds[1] for bounds in all_bounds)
    max_x = max(bounds[2] for bounds in all_bounds)
    max_y = max(bounds[3] for bounds in all_bounds)
    pad_x = (max_x - min_x) * 0.07
    pad_y = (max_y - min_y) * 0.08

    axis.set_xlim(min_x - pad_x, max_x + pad_x)
    axis.set_ylim(min_y - pad_y, max_y + pad_y)
    axis.set_aspect("equal")
    axis.set_facecolor("#f7f3ea")
    axis.grid(color="#d9d3c7", linestyle="--", linewidth=0.7, alpha=0.8)
    axis.xaxis.set_major_formatter(FuncFormatter(axis_number_formatter))
    axis.yaxis.set_major_formatter(FuncFormatter(axis_number_formatter))
    axis.set_xlabel("Easting (m, WGS 84 / UTM zone 19S)")
    axis.set_ylabel("Northing (m, WGS 84 / UTM zone 19S)")
    axis.set_title(
        "Southern Peru Satellite Survey Ground-Control Areas\n"
        "Exact survey extents from S2; site counts from paper Table 1; participant marks from S4 easting clusters",
        fontsize=14,
        pad=16,
    )

    figure.text(
        0.5,
        0.03,
        "Note: the published S3 and S4 northing fields are inconsistent in the supplements, so this map uses exact extent polygons and count summaries rather than guessed point placements.",
        ha="center",
        fontsize=9,
        color="#4d5966",
    )
    figure.tight_layout(rect=(0, 0.06, 1, 1))

    png_path = OUTPUT_DIR / "survey_area_map.png"
    svg_path = OUTPUT_DIR / "survey_area_map.svg"
    figure.savefig(png_path, dpi=220)
    figure.savefig(svg_path)
    plt.close(figure)
    return png_path, svg_path


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    region_polygons = load_extent_polygons()
    participant_counts = load_participant_mark_counts()
    area_geometries = build_area_geometries(region_polygons)

    summary_path = write_summary_csv(area_geometries, participant_counts)
    geojson_path = write_geojson(area_geometries, participant_counts)
    png_path, svg_path = plot_map(area_geometries, participant_counts)

    print(f"Wrote {summary_path.relative_to(ROOT)}")
    print(f"Wrote {geojson_path.relative_to(ROOT)}")
    print(f"Wrote {png_path.relative_to(ROOT)}")
    print(f"Wrote {svg_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
