# Dataset Inventory

Derived files were generated from locally available supplements and raw text data.

Figure review summary:
- PLOS ONE 2024 figures were not digitized because the source tables and coordinate files are available directly in the supplements.
- Quaternary Research 2023 figures were not digitized because the source trauma table, code supplement, and Quelccaya NOAA climate series were recovered directly.
- PNAS 2024 supplement URLs were identified, but local download is still blocked by the PMC proof-of-work gate.

## CADB Andean Cranial Trauma Compilation

| Asset | Type | Status | Derived file | Source | Notes |
| --- | --- | --- | --- | --- | --- |
| cranialtrauma | tabular_csv | derived | `derived_datasets/cadb_andean_cranial_trauma/cranialtrauma.csv` | https://www.cadb.pitt.edu/arkush/cranialtrauma.xlsx | Header recovered from the XLSX supplement and paired with the lighter-weight CSV-like text export. |

## Snyder & Haas 2024 PLOS ONE

| Asset | Type | Status | Derived file | Source | Notes |
| --- | --- | --- | --- | --- | --- |
| analysis_script | code_text | derived | `derived_datasets/plos_satellite_survey_2024/satellite_survey_analysis_script.txt` | https://doi.org/10.1371/journal.pone.0292272.s001 | Extracted plain text from the DOCX supplement. |
| survey_area_extent | tabular_csv | derived | `derived_datasets/plos_satellite_survey_2024/survey_area_extent.csv` | https://doi.org/10.1371/journal.pone.0292272.s002 | Coordinate-system note omitted from CSV header rows; raw values preserved. |
| archaeological_sites | tabular_csv | derived | `derived_datasets/plos_satellite_survey_2024/archaeological_sites.csv` | https://doi.org/10.1371/journal.pone.0292272.s003 | Northing values appear malformed in the publisher workbook; exported verbatim rather than guessed. |
| participant_results | tabular_csv | derived | `derived_datasets/plos_satellite_survey_2024/participant_results.csv` | https://doi.org/10.1371/journal.pone.0292272.s004 | Northing values are preserved exactly as stored in the supplement, despite inconsistency with the workbook note. |

## Snyder & Arkush 2024 PNAS

| Asset | Type | Status | Derived file | Source | Notes |
| --- | --- | --- | --- | --- | --- |
| remote_asset_manifest | manifest_csv | derived | `derived_datasets/pnas_violence_2024/pnas_2410078121_remote_assets.csv` | https://pmc.ncbi.nlm.nih.gov/articles/PMC11536129/ | Remote-only manifest for the PMC supplement assets that are still gated. |
| dataset_s1 | remote_csv | link_only | `-` | https://pmc.ncbi.nlm.nih.gov/articles/instance/11536129/bin/pnas.2410078121.sd01.csv | Identified from the official PMC article, but not downloaded locally yet. |
| software_s1 | remote_txt | link_only | `-` | https://pmc.ncbi.nlm.nih.gov/articles/instance/11536129/bin/pnas.2410078121.sd02.txt | Identified from the official PMC article, but not downloaded locally yet. |
| software_s2 | remote_txt | link_only | `-` | https://pmc.ncbi.nlm.nih.gov/articles/instance/11536129/bin/pnas.2410078121.sd03.txt | Identified from the official PMC article, but not downloaded locally yet. |

## Snyder & Haas 2023 Quaternary Research

| Asset | Type | Status | Derived file | Source | Notes |
| --- | --- | --- | --- | --- | --- |
| cranial_trauma_by_site_period | tabular_csv | derived | `derived_datasets/quaternary_2023/cranial_trauma_by_site_period.csv` | https://static.cambridge.org/content/id/urn:cambridge.org:id:article:S0033589423000236/resource/name/S0033589423000236sup001.xlsx | Direct CSV export of the Cambridge data supplement. |
| analysis_script | code_text | derived | `derived_datasets/quaternary_2023/climate_change_and_violence_script.txt` | https://static.cambridge.org/content/id/urn:cambridge.org:id:article:S0033589423000236/resource/name/S0033589423000236sup002.docx | Extracted plain text from the DOCX code supplement. |
| quelccaya_summit_core | tabular_csv | derived | `derived_datasets/quaternary_2023/quelccaya_summit_core.csv` | https://doi.org/10.25921/sp6t-sy70 | Annual Quelccaya summit-core climate series used for the accumulation figure. |
| quelccaya_core1 | tabular_csv | derived | `derived_datasets/quaternary_2023/quelccaya_core1.csv` | https://doi.org/10.25921/sp6t-sy70 | Core 1 annual climate series from the same NOAA Quelccaya dataset. |
| quelccaya_field_conductivity | tabular_csv | derived | `derived_datasets/quaternary_2023/quelccaya_field_conductivity.csv` | https://doi.org/10.25921/sp6t-sy70 | Field conductivity series from NOAA, exported from the raw text table. |
| quelccaya_binary_workbook | raw_binary | raw_only | `-` | https://doi.org/10.25921/sp6t-sy70 | Downloaded raw NOAA workbook retained as-is; text exports above are the normalized versions. |
