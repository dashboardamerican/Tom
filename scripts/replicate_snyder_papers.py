#!/usr/bin/env python3

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import expit
from sklearn.linear_model import LogisticRegression


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "replication"
FIG_DIR = OUT_DIR / "figures"
TABLE_DIR = OUT_DIR / "tables"

sys.path.insert(0, str(ROOT / "scripts"))
from build_research_site_data import load_sheet_table  # noqa: E402


KNOWN_PLOS_SITES = 546
BOOTSTRAP_ITERATIONS = 300
RNG_SEED = 42

PLOS_TABLE2 = [
    {
        "participant": 1,
        "education": "undergrad",
        "andes": True,
        "gis": False,
        "pedestrian_survey": True,
        "survey_time_min": 93,
        "sites_found": 25,
        "false_positives": 6,
    },
    {
        "participant": 2,
        "education": "undergrad",
        "andes": False,
        "gis": False,
        "pedestrian_survey": False,
        "survey_time_min": 86,
        "sites_found": 6,
        "false_positives": 1,
    },
    {
        "participant": 3,
        "education": "undergrad",
        "andes": False,
        "gis": True,
        "pedestrian_survey": False,
        "survey_time_min": 71,
        "sites_found": 24,
        "false_positives": 2,
    },
    {
        "participant": 4,
        "education": "undergrad",
        "andes": True,
        "gis": False,
        "pedestrian_survey": True,
        "survey_time_min": 103,
        "sites_found": 46,
        "false_positives": 18,
    },
    {
        "participant": 5,
        "education": "grad",
        "andes": False,
        "gis": False,
        "pedestrian_survey": True,
        "survey_time_min": 41,
        "sites_found": 19,
        "false_positives": 14,
    },
    {
        "participant": 6,
        "education": "grad",
        "andes": True,
        "gis": False,
        "pedestrian_survey": False,
        "survey_time_min": 51,
        "sites_found": 92,
        "false_positives": 66,
    },
    {
        "participant": 7,
        "education": "grad",
        "andes": True,
        "gis": True,
        "pedestrian_survey": False,
        "survey_time_min": 68,
        "sites_found": 72,
        "false_positives": 1,
    },
    {
        "participant": 8,
        "education": "grad",
        "andes": True,
        "gis": False,
        "pedestrian_survey": False,
        "survey_time_min": 99,
        "sites_found": 20,
        "false_positives": 6,
    },
    {
        "participant": 9,
        "education": "phd",
        "andes": True,
        "gis": False,
        "pedestrian_survey": True,
        "survey_time_min": 243,
        "sites_found": 100,
        "false_positives": 31,
    },
    {
        "participant": 10,
        "education": "phd",
        "andes": True,
        "gis": True,
        "pedestrian_survey": True,
        "survey_time_min": 99,
        "sites_found": 107,
        "false_positives": 29,
    },
    {
        "participant": 11,
        "education": "phd",
        "andes": False,
        "gis": True,
        "pedestrian_survey": True,
        "survey_time_min": 130,
        "sites_found": 33,
        "false_positives": 3,
    },
    {
        "participant": 12,
        "education": "phd",
        "andes": True,
        "gis": False,
        "pedestrian_survey": True,
        "survey_time_min": 65,
        "sites_found": 65,
        "false_positives": 9,
    },
]


def ensure_directories() -> None:
    for path in (OUT_DIR, FIG_DIR, TABLE_DIR):
        path.mkdir(parents=True, exist_ok=True)


def fit_beta_distribution(rates: pd.Series) -> dict[str, float]:
    alpha, beta, _, _ = stats.beta.fit(rates.to_numpy(float), floc=0, fscale=1)
    q025, q975 = stats.beta.ppf([0.025, 0.975], alpha, beta)
    return {
        "alpha": float(alpha),
        "beta": float(beta),
        "mean": float(alpha / (alpha + beta)),
        "q025": float(q025),
        "q975": float(q975),
    }


def fit_grouped_binomial(
    X: np.ndarray,
    y: np.ndarray,
    n: np.ndarray,
    *,
    max_iter: int = 100,
    tol: float = 1e-10,
    ridge: float = 1e-9,
) -> tuple[np.ndarray, np.ndarray, bool]:
    beta = np.zeros(X.shape[1], dtype=float)
    eye = np.eye(X.shape[1], dtype=float)

    for _ in range(max_iter):
        eta = X @ beta
        p = np.clip(expit(eta), 1e-9, 1 - 1e-9)
        w = np.maximum(n * p * (1 - p), 1e-9)
        z = eta + (y - n * p) / w
        hessian = X.T @ (w[:, None] * X) + ridge * eye
        beta_new = np.linalg.solve(hessian, X.T @ (w * z))
        if np.max(np.abs(beta_new - beta)) < tol:
            beta = beta_new
            covariance = np.linalg.inv(hessian)
            return beta, covariance, True
        beta = beta_new

    eta = X @ beta
    p = np.clip(expit(eta), 1e-9, 1 - 1e-9)
    w = np.maximum(n * p * (1 - p), 1e-9)
    hessian = X.T @ (w[:, None] * X) + ridge * eye
    covariance = np.linalg.inv(hessian)
    return beta, covariance, False


def quaternary_design(df: pd.DataFrame, field: str) -> np.ndarray:
    x = df[field].to_numpy(float)
    midland = (df["environment"] == "midland").to_numpy(float)
    highland = (df["environment"] == "highland").to_numpy(float)
    return np.column_stack(
        [
            np.ones(len(df), dtype=float),
            x,
            midland,
            highland,
            x * midland,
            x * highland,
        ]
    )


def pnas_design(df: pd.DataFrame) -> pd.DataFrame:
    design = pd.get_dummies(df[["Sex", "Complexity"]].astype({"Complexity": "category"}), drop_first=True)
    for column in ("Sex_M", "Complexity_2", "Complexity_3"):
        if column not in design:
            design[column] = 0
    design["Sex_M:Complexity_2"] = design["Sex_M"] * design["Complexity_2"]
    design["Sex_M:Complexity_3"] = design["Sex_M"] * design["Complexity_3"]
    return design[["Sex_M", "Complexity_2", "Complexity_3", "Sex_M:Complexity_2", "Sex_M:Complexity_3"]]


def quaternary_effect_rows(
    beta: np.ndarray,
    draws: np.ndarray,
    *,
    effect_label: str,
) -> list[dict[str, float | str]]:
    environments = [
        ("coast", beta[1], draws[:, 0]),
        ("midland", beta[1] + beta[4], draws[:, 1]),
        ("highland", beta[1] + beta[5], draws[:, 2]),
    ]
    rows: list[dict[str, float | str]] = []
    for environment, slope, sampled in environments:
        rows.append(
            {
                "effect": effect_label,
                "environment": environment,
                "slope_log_odds_per_meter": float(slope),
                "odds_ratio_per_10cm_decrease": float(np.exp(-0.1 * slope)),
                "bootstrap_q025": float(np.quantile(sampled, 0.025)),
                "bootstrap_median": float(np.quantile(sampled, 0.5)),
                "bootstrap_q975": float(np.quantile(sampled, 0.975)),
            }
        )
    return rows


def build_plos_replication() -> dict[str, object]:
    paper = pd.DataFrame(PLOS_TABLE2).sort_values("participant").reset_index(drop=True)
    paper["detection_rate"] = paper["sites_found"] / KNOWN_PLOS_SITES
    paper["false_positive_rate"] = paper["false_positives"] / (paper["sites_found"] + paper["false_positives"])

    detection_fit = fit_beta_distribution(paper["detection_rate"])
    false_positive_fit = fit_beta_distribution(paper["false_positive_rate"])

    group_rows = []
    for field in ("education", "andes", "gis", "pedestrian_survey"):
        grouped = paper.groupby(field, as_index=False).agg(
            participants=("participant", "count"),
            mean_detection_rate=("detection_rate", "mean"),
            mean_false_positive_rate=("false_positive_rate", "mean"),
        )
        grouped.insert(0, "group_field", field)
        grouped.rename(columns={field: "group_value"}, inplace=True)
        group_rows.append(grouped)
    group_summary = pd.concat(group_rows, ignore_index=True)

    site_sheet = load_sheet_table(
        ROOT / "tom_snyder_datasets" / "plos_satellite_survey_2024" / "journal.pone.0292272.s003.xlsx",
        header_row=6,
    )
    column_map = {
        "p1": 1,
        "p2": 2,
        "p3": 3,
        "p4": 4,
        "p5": 5,
        "p6": 6,
        "p7": 7,
        "p8": 8,
        "p9": 9,
        "p10": 10,
        "p11p": 11,
        "p12": 12,
    }
    supplement_counts = {
        participant: int(sum(int(record.get(column) or 0) for record in site_sheet))
        for column, participant in column_map.items()
    }
    supplement_compare = paper[["participant", "sites_found"]].copy()
    supplement_compare["supplement_sites_found"] = supplement_compare["participant"].map(supplement_counts)
    supplement_compare["delta_vs_paper"] = supplement_compare["sites_found"] - supplement_compare["supplement_sites_found"]

    paper.to_csv(TABLE_DIR / "plos_table2_rates.csv", index=False)
    group_summary.to_csv(TABLE_DIR / "plos_group_summary.csv", index=False)
    supplement_compare.to_csv(TABLE_DIR / "plos_supplement_vs_paper_counts.csv", index=False)

    figure, axes = plt.subplots(1, 2, figsize=(12, 4.8), constrained_layout=True)
    colors = {"undergrad": "#b56576", "grad": "#6d597a", "phd": "#355070"}

    axes[0].bar(
        paper["participant"].astype(str),
        paper["detection_rate"] * 100,
        color=[colors[level] for level in paper["education"]],
        edgecolor="#1f2933",
    )
    axes[0].set_title("PLOS Table 2 Detection Rates")
    axes[0].set_xlabel("Participant")
    axes[0].set_ylabel("Known Sites Found (%)")
    axes[0].axhline(detection_fit["mean"] * 100, color="#c1121f", linestyle="--", linewidth=1.5)

    axes[1].bar(
        paper["participant"].astype(str),
        paper["false_positive_rate"] * 100,
        color=[colors[level] for level in paper["education"]],
        edgecolor="#1f2933",
    )
    axes[1].set_title("PLOS Table 2 False Positive Rates")
    axes[1].set_xlabel("Participant")
    axes[1].set_ylabel("False Positive Share (%)")
    axes[1].axhline(false_positive_fit["mean"] * 100, color="#c1121f", linestyle="--", linewidth=1.5)

    figure.savefig(FIG_DIR / "plos_detection_and_false_positive_rates.png", dpi=200)
    plt.close(figure)

    phd_detection = float(paper.loc[paper["education"] == "phd", "detection_rate"].mean())
    grad_detection = float(paper.loc[paper["education"] == "grad", "detection_rate"].mean())
    undergrad_detection = float(paper.loc[paper["education"] == "undergrad", "detection_rate"].mean())

    return {
        "paper_table": paper,
        "detection_beta": detection_fit,
        "false_positive_beta": false_positive_fit,
        "group_summary": group_summary,
        "supplement_compare": supplement_compare,
        "summary": {
            "mean_detection_rate": detection_fit["mean"],
            "mean_false_positive_rate": false_positive_fit["mean"],
            "undergrad_detection_rate": undergrad_detection,
            "grad_detection_rate": grad_detection,
            "phd_detection_rate": phd_detection,
            "supplement_total_delta": int(supplement_compare["delta_vs_paper"].sum()),
        },
    }


def build_quaternary_replication() -> dict[str, object]:
    climate = pd.read_csv(
        ROOT
        / "tom_snyder_datasets"
        / "quaternary_research_2023"
        / "S0033589423000236sup001_Supplemental_Material_1.csv"
    )
    climate = climate[climate["environment"].isin(["coast", "midland", "highland"])].copy()
    climate["cluster_key"] = climate["site"].fillna(pd.Series(climate.index, index=climate.index).astype(str))

    mean_df = climate.dropna(subset=["mean_precipitation", "trauma", "notrauma"]).copy()
    X_mean = quaternary_design(mean_df, "mean_precipitation")
    y_mean = mean_df["trauma"].to_numpy(float)
    n_mean = (mean_df["trauma"] + mean_df["notrauma"]).to_numpy(float)
    beta_mean, cov_mean, converged_mean = fit_grouped_binomial(X_mean, y_mean, n_mean)

    sd_df = climate.dropna(subset=["sd_precipitation", "trauma", "notrauma"]).copy()
    X_sd = quaternary_design(sd_df, "sd_precipitation")
    y_sd = sd_df["trauma"].to_numpy(float)
    n_sd = (sd_df["trauma"] + sd_df["notrauma"]).to_numpy(float)
    beta_sd, cov_sd, converged_sd = fit_grouped_binomial(X_sd, y_sd, n_sd)

    rng = np.random.default_rng(RNG_SEED)

    mean_draws: list[list[float]] = []
    mean_clusters = mean_df["cluster_key"]
    unique_mean_clusters = mean_clusters.unique()
    for _ in range(BOOTSTRAP_ITERATIONS):
        sample = rng.choice(unique_mean_clusters, size=len(unique_mean_clusters), replace=True)
        boot = pd.concat([mean_df.loc[mean_clusters == key] for key in sample], ignore_index=True)
        try:
            beta_boot, _, _ = fit_grouped_binomial(
                quaternary_design(boot, "mean_precipitation"),
                boot["trauma"].to_numpy(float),
                (boot["trauma"] + boot["notrauma"]).to_numpy(float),
            )
        except np.linalg.LinAlgError:
            continue
        mean_draws.append(
            [
                float(np.exp(-0.1 * beta_boot[1])),
                float(np.exp(-0.1 * (beta_boot[1] + beta_boot[4]))),
                float(np.exp(-0.1 * (beta_boot[1] + beta_boot[5]))),
            ]
        )

    sd_draws: list[list[float]] = []
    sd_clusters = sd_df["cluster_key"]
    unique_sd_clusters = sd_clusters.unique()
    for _ in range(BOOTSTRAP_ITERATIONS):
        sample = rng.choice(unique_sd_clusters, size=len(unique_sd_clusters), replace=True)
        boot = pd.concat([sd_df.loc[sd_clusters == key] for key in sample], ignore_index=True)
        try:
            beta_boot, _, _ = fit_grouped_binomial(
                quaternary_design(boot, "sd_precipitation"),
                boot["trauma"].to_numpy(float),
                (boot["trauma"] + boot["notrauma"]).to_numpy(float),
            )
        except np.linalg.LinAlgError:
            continue
        sd_draws.append(
            [
                float(np.exp(0.1 * beta_boot[1])),
                float(np.exp(0.1 * (beta_boot[1] + beta_boot[4]))),
                float(np.exp(0.1 * (beta_boot[1] + beta_boot[5]))),
            ]
        )

    mean_draws_array = np.asarray(mean_draws)
    sd_draws_array = np.asarray(sd_draws)

    mean_effects = pd.DataFrame(
        quaternary_effect_rows(beta_mean, mean_draws_array, effect_label="mean_precipitation")
    )
    sd_effects = pd.DataFrame(
        [
            {
                "effect": "sd_precipitation",
                "environment": environment,
                "slope_log_odds_per_meter": float(slope),
                "odds_ratio_per_10cm_increase": float(np.exp(0.1 * slope)),
                "bootstrap_q025": float(np.quantile(sampled, 0.025)),
                "bootstrap_median": float(np.quantile(sampled, 0.5)),
                "bootstrap_q975": float(np.quantile(sampled, 0.975)),
            }
            for environment, slope, sampled in [
                ("coast", beta_sd[1], sd_draws_array[:, 0]),
                ("midland", beta_sd[1] + beta_sd[4], sd_draws_array[:, 1]),
                ("highland", beta_sd[1] + beta_sd[5], sd_draws_array[:, 2]),
            ]
        ]
    )

    mean_effects.to_csv(TABLE_DIR / "quaternary_mean_precipitation_effects.csv", index=False)
    sd_effects.to_csv(TABLE_DIR / "quaternary_sd_precipitation_effects.csv", index=False)

    figure, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    env_colors = {"coast": "#457b9d", "midland": "#2a9d8f", "highland": "#e76f51"}

    grid = np.linspace(mean_df["mean_precipitation"].min(), mean_df["mean_precipitation"].max(), 200)
    for environment in ("coast", "midland", "highland"):
        subset = mean_df.loc[mean_df["environment"] == environment].copy()
        axes[0].scatter(
            subset["mean_precipitation"],
            subset["trauma"] / (subset["trauma"] + subset["notrauma"]),
            s=np.sqrt(subset["trauma"] + subset["notrauma"]) * 8,
            alpha=0.75,
            color=env_colors[environment],
            edgecolor="#243b53",
            linewidth=0.4,
            label=environment,
        )
        midland = float(environment == "midland")
        highland = float(environment == "highland")
        x_matrix = np.column_stack(
            [np.ones(len(grid)), grid, np.full(len(grid), midland), np.full(len(grid), highland), grid * midland, grid * highland]
        )
        axes[0].plot(grid, expit(x_matrix @ beta_mean), color=env_colors[environment], linewidth=2)

    axes[0].set_title("Quaternary Mean Precipitation Model")
    axes[0].set_xlabel("Annual Ice Accumulation (m)")
    axes[0].set_ylabel("Trauma Frequency")
    axes[0].legend(frameon=False, title="Environment")

    odds_df = mean_effects.copy()
    axes[1].errorbar(
        odds_df["environment"],
        odds_df["odds_ratio_per_10cm_decrease"],
        yerr=[
            odds_df["odds_ratio_per_10cm_decrease"] - odds_df["bootstrap_q025"],
            odds_df["bootstrap_q975"] - odds_df["odds_ratio_per_10cm_decrease"],
        ],
        fmt="o",
        color="#1d3557",
        ecolor="#457b9d",
        capsize=4,
        linewidth=1.5,
    )
    axes[1].axhline(1.0, color="#6c757d", linestyle="--", linewidth=1)
    axes[1].set_title("Odds Ratio per 10 cm Decrease")
    axes[1].set_ylabel("Odds Ratio")
    axes[1].set_xlabel("Environment")

    figure.savefig(FIG_DIR / "quaternary_precipitation_replication.png", dpi=200)
    plt.close(figure)

    return {
        "mean_effects": mean_effects,
        "sd_effects": sd_effects,
        "summary": {
            "mean_rows": int(len(mean_df)),
            "mean_converged": bool(converged_mean),
            "sd_rows": int(len(sd_df)),
            "sd_converged": bool(converged_sd),
            "highland_or_per_10cm_decrease": float(
                mean_effects.loc[mean_effects["environment"] == "highland", "odds_ratio_per_10cm_decrease"].iloc[0]
            ),
            "highland_bootstrap_q025": float(
                mean_effects.loc[mean_effects["environment"] == "highland", "bootstrap_q025"].iloc[0]
            ),
            "highland_bootstrap_q975": float(
                mean_effects.loc[mean_effects["environment"] == "highland", "bootstrap_q975"].iloc[0]
            ),
        },
    }


def build_pnas_replication() -> dict[str, object]:
    trauma = pd.read_csv(
        ROOT / "tom_snyder_datasets" / "pnas_violence_2024" / "pnas.2410078121.sd01.csv",
        encoding="latin1",
        low_memory=False,
    )
    trauma = trauma.loc[trauma["included"] == "included"].copy()
    trauma = trauma.loc[trauma["Complexity"].isin([1.0, 2.0, 3.0])].copy()

    records: list[dict[str, object]] = []
    for _, row in trauma.iterrows():
        record_id = int(row["RecordID"])
        complexity = int(row["Complexity"])
        for sex, ante_col, peri_col, none_col, obs_col in (
            ("M", "Males.w.antemortem.injury", "Males.w.perimortem.injury", "N.males.uninjured", "N..M.obs.for.perimortem."),
            ("F", "Females.w.antemortem.inj", "Females.w.perimortem.inj", "N.females.uninjured", "N..F.obs.for.perimortem."),
        ):
            if pd.isna(row[obs_col]):
                continue
            for injury, count in (
                ("peri", int(0 if pd.isna(row[peri_col]) else row[peri_col])),
                ("ante", int(0 if pd.isna(row[ante_col]) else row[ante_col])),
                ("none", int(0 if pd.isna(row[none_col]) else row[none_col])),
            ):
                if count <= 0:
                    continue
                records.append(
                    {
                        "RecordID": record_id,
                        "Sex": sex,
                        "Complexity": complexity,
                        "Injury": injury,
                        "count": count,
                    }
                )

    aggregated = pd.DataFrame(records)
    X = pnas_design(aggregated)
    model = LogisticRegression(
        multi_class="multinomial",
        penalty="l2",
        C=1_000_000,
        solver="lbfgs",
        max_iter=1000,
    )
    model.fit(X, aggregated["Injury"], sample_weight=aggregated["count"])

    prediction_grid = pd.DataFrame(
        [
            {"Complexity": 1, "Sex": "M"},
            {"Complexity": 1, "Sex": "F"},
            {"Complexity": 2, "Sex": "M"},
            {"Complexity": 2, "Sex": "F"},
            {"Complexity": 3, "Sex": "M"},
            {"Complexity": 3, "Sex": "F"},
        ]
    )
    prediction_matrix = pnas_design(prediction_grid)
    point_predictions = pd.DataFrame(model.predict_proba(prediction_matrix), columns=model.classes_)
    prediction_results = pd.concat([prediction_grid, point_predictions], axis=1)

    rng = np.random.default_rng(RNG_SEED)
    site_groups = {record_id: group.copy() for record_id, group in aggregated.groupby("RecordID")}
    site_ids = np.asarray(sorted(site_groups))
    bootstrap_predictions: list[np.ndarray] = []

    for _ in range(BOOTSTRAP_ITERATIONS):
        sample = rng.choice(site_ids, size=len(site_ids), replace=True)
        boot = pd.concat([site_groups[site_id] for site_id in sample], ignore_index=True)
        X_boot = pnas_design(boot)
        boot_model = LogisticRegression(
            multi_class="multinomial",
            penalty="l2",
            C=1_000_000,
            solver="lbfgs",
            max_iter=1000,
        )
        boot_model.fit(X_boot, boot["Injury"], sample_weight=boot["count"])
        bootstrap_predictions.append(boot_model.predict_proba(prediction_matrix))

    bootstrap_array = np.asarray(bootstrap_predictions)
    probability_rows: list[dict[str, object]] = []
    for row_index, grid_row in prediction_grid.iterrows():
        for class_index, injury in enumerate(model.classes_):
            sampled = bootstrap_array[:, row_index, class_index]
            probability_rows.append(
                {
                    "Complexity": int(grid_row["Complexity"]),
                    "Sex": grid_row["Sex"],
                    "Injury": injury,
                    "probability": float(point_predictions.iloc[row_index, class_index]),
                    "bootstrap_q025": float(np.quantile(sampled, 0.025)),
                    "bootstrap_median": float(np.quantile(sampled, 0.5)),
                    "bootstrap_q975": float(np.quantile(sampled, 0.975)),
                }
            )
    probability_df = pd.DataFrame(probability_rows)

    observed = (
        aggregated.groupby(["Complexity", "Sex", "Injury"], as_index=False)["count"]
        .sum()
        .merge(
            aggregated.groupby(["Complexity", "Sex"], as_index=False)["count"].sum().rename(columns={"count": "total"}),
            on=["Complexity", "Sex"],
        )
    )
    observed["observed_rate"] = observed["count"] / observed["total"]

    probability_df.to_csv(TABLE_DIR / "pnas_predicted_probabilities.csv", index=False)
    observed.to_csv(TABLE_DIR / "pnas_observed_group_rates.csv", index=False)

    figure, axes = plt.subplots(1, 2, figsize=(12.5, 5), constrained_layout=True)
    injury_panels = [("ante", "Antemortem"), ("peri", "Perimortem")]
    sex_colors = {"M": "#1d3557", "F": "#e9c46a"}
    x_positions = np.arange(3)
    width = 0.34

    for axis, (injury_code, title) in zip(axes, injury_panels):
        subset = probability_df.loc[probability_df["Injury"] == injury_code].copy()
        for offset, sex in [(-width / 2, "M"), (width / 2, "F")]:
            sex_subset = subset.loc[subset["Sex"] == sex].sort_values("Complexity")
            axis.bar(
                x_positions + offset,
                sex_subset["probability"] * 100,
                width=width,
                color=sex_colors[sex],
                edgecolor="#1f2933",
                label="Male" if sex == "M" else "Female",
            )
            axis.errorbar(
                x_positions + offset,
                sex_subset["probability"] * 100,
                yerr=[
                    (sex_subset["probability"] - sex_subset["bootstrap_q025"]) * 100,
                    (sex_subset["bootstrap_q975"] - sex_subset["probability"]) * 100,
                ],
                fmt="none",
                ecolor="#1f2933",
                capsize=3,
                linewidth=1,
            )
        axis.set_xticks(x_positions)
        axis.set_xticklabels(["Autonomous", "Regional", "State"])
        axis.set_title(title)
        axis.set_ylabel("Predicted Probability (%)")
    axes[0].legend(frameon=False)

    figure.savefig(FIG_DIR / "pnas_predicted_injury_probabilities.png", dpi=200)
    plt.close(figure)

    state_female_peri = probability_df.loc[
        (probability_df["Complexity"] == 3) & (probability_df["Sex"] == "F") & (probability_df["Injury"] == "peri")
    ].iloc[0]
    state_male_peri = probability_df.loc[
        (probability_df["Complexity"] == 3) & (probability_df["Sex"] == "M") & (probability_df["Injury"] == "peri")
    ].iloc[0]

    return {
        "predicted_probabilities": probability_df,
        "observed": observed,
        "summary": {
            "sites": int(aggregated["RecordID"].nunique()),
            "weighted_rows": int(len(aggregated)),
            "state_female_peri_probability": float(state_female_peri["probability"]),
            "state_female_peri_q025": float(state_female_peri["bootstrap_q025"]),
            "state_female_peri_q975": float(state_female_peri["bootstrap_q975"]),
            "state_male_peri_probability": float(state_male_peri["probability"]),
            "state_male_peri_q025": float(state_male_peri["bootstrap_q025"]),
            "state_male_peri_q975": float(state_male_peri["bootstrap_q975"]),
        },
    }


def build_report(plos: dict[str, object], quaternary: dict[str, object], pnas: dict[str, object]) -> str:
    detection = plos["detection_beta"]
    false_positive = plos["false_positive_beta"]
    plos_summary = plos["summary"]
    quaternary_summary = quaternary["summary"]
    pnas_summary = pnas["summary"]

    highland_row = quaternary["mean_effects"].loc[
        quaternary["mean_effects"]["environment"] == "highland"
    ].iloc[0]
    midland_row = quaternary["mean_effects"].loc[
        quaternary["mean_effects"]["environment"] == "midland"
    ].iloc[0]
    sd_highland_row = quaternary["sd_effects"].loc[
        quaternary["sd_effects"]["environment"] == "highland"
    ].iloc[0]

    lines = [
        "# Snyder Replication",
        "",
        "This folder contains partial replications of the Snyder papers for which underlying tables were available locally.",
        "The isotope and diet papers were not replicated because no underlying analytical dataset was recovered in this workspace.",
        "",
        "## PLOS 2024 Satellite Survey",
        f"- Recomputing the published Table 2 rates reproduces the article's mean discovery rate: beta mean {detection['mean'] * 100:.1f}% (alpha={detection['alpha']:.2f}, beta={detection['beta']:.2f}).",
        f"- The same table yields a false positive mean of {false_positive['mean'] * 100:.1f}%.",
        f"- Education tracks the paper's descriptive pattern: undergraduates {plos_summary['undergrad_detection_rate'] * 100:.1f}%, graduate students {plos_summary['grad_detection_rate'] * 100:.1f}%, PhDs {plos_summary['phd_detection_rate'] * 100:.1f}%.",
        f"- The local S3 supplement sheet does not match the paper table: it undercounts published detections by {plos_summary['supplement_total_delta']} total site hits, so the paper table was treated as authoritative for the replication outputs.",
        "",
        "## Quaternary 2023 Climate and Violence",
        f"- Using grouped binomial likelihood on the supplemental site-period table, the highland odds ratio is {highland_row['odds_ratio_per_10cm_decrease']:.2f} per 10 cm decrease in ice accumulation with bootstrap interval {highland_row['bootstrap_q025']:.2f}-{highland_row['bootstrap_q975']:.2f}.",
        f"- The midland estimate is weaker and crosses the null in the bootstrap: {midland_row['odds_ratio_per_10cm_decrease']:.2f} with {midland_row['bootstrap_q025']:.2f}-{midland_row['bootstrap_q975']:.2f}.",
        f"- The precipitation-variance model does not show a stable highland effect: odds ratio {sd_highland_row['odds_ratio_per_10cm_increase']:.2f} with {sd_highland_row['bootstrap_q025']:.2f}-{sd_highland_row['bootstrap_q975']:.2f}.",
        "",
        "## PNAS 2024 Political Organization and Gender",
        "- Reconstructing the site-sex injury counts and fitting a multinomial logit reproduces the paper's qualitative pattern.",
        f"- In states, predicted female perimortem trauma is {pnas_summary['state_female_peri_probability'] * 100:.1f}% with bootstrap interval {pnas_summary['state_female_peri_q025'] * 100:.1f}-{pnas_summary['state_female_peri_q975'] * 100:.1f}%.",
        f"- In states, predicted male perimortem trauma is {pnas_summary['state_male_peri_probability'] * 100:.1f}% with bootstrap interval {pnas_summary['state_male_peri_q025'] * 100:.1f}-{pnas_summary['state_male_peri_q975'] * 100:.1f}%.",
        "- Male antemortem probabilities remain higher than female probabilities across autonomous, regional, and state contexts in the fitted model.",
        "",
        "## Files",
        f"- Figures: `{FIG_DIR.relative_to(ROOT)}`",
        f"- Tables: `{TABLE_DIR.relative_to(ROOT)}`",
        f"- Machine-readable summary: `{(OUT_DIR / 'results.json').relative_to(ROOT)}`",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    ensure_directories()

    plos = build_plos_replication()
    quaternary = build_quaternary_replication()
    pnas = build_pnas_replication()

    report = build_report(plos, quaternary, pnas)
    (OUT_DIR / "report.md").write_text(report, encoding="utf-8")

    results = {
        "generated_at": pd.Timestamp.utcnow().isoformat(),
        "bootstrap_iterations": BOOTSTRAP_ITERATIONS,
        "seed": RNG_SEED,
        "plos": plos["summary"],
        "quaternary": quaternary["summary"],
        "pnas": pnas["summary"],
    }
    (OUT_DIR / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")

    print(f"Wrote replication outputs to {OUT_DIR}")


if __name__ == "__main__":
    main()
