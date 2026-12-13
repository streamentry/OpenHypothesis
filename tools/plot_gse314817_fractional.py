#!/usr/bin/env python3
"""Render the fixed GSE314817 descriptive figure from immutable saved outputs.

No upstream matrix, normalization, model fitting, or new summary statistics.
Software: MIT. Original figure: CC BY 4.0, OpenHypothesis contributors.
"""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import platform
import struct
import sys

sys.dont_write_bytecode = True

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager, ft2font
import numpy as np
import PIL


ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "research/analyses/OH-0002/gse314817-fractional-descriptive"
GENERATOR = "tools/plot_gse314817_fractional.py"
ANALYSIS_ID = "OH-0002-GSE314817-fractional-descriptive-v1.1"
FREEZE = "05374881d05ae0d975b42ea3a2dc2743aaaee014"
RESULT_SHA256 = "86e2ef8b79af4a1081e52df9181ba6f34179569d649ad546700e8d0012530369"
AGES = (6, 12, 18, 21, 24, 27)
MODELS = ("age_only", "age_plus_both_markers")
SETS = ("full", *(f"omit_age_{age}" for age in AGES))
VALUE = "Cd38_log2_normalized_plus_one"
MEAN = "Cd38_mean_log2_normalized_plus_one"
AGE_TERM = "age_per_12_months"
BLUE, RUST, INK = "#245c85", "#ad4d2f", "#24343f"


def digest(path):
    content = path.read_bytes()
    return {"bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}


def csv_rows(name):
    with (DIRECTORY / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_saved_outputs():
    results_path = DIRECTORY / "results.json"
    if digest(results_path)["sha256"] != RESULT_SHA256:
        raise ValueError("The immutable result identity differs from the reviewed execution")
    result = json.loads(results_path.read_text())
    execution = json.loads((DIRECTORY / "execution.json").read_text())
    if (result["analysis_id"] != ANALYSIS_ID
            or result["provenance"]["public_freeze_commit"] != FREEZE
            or execution["provenance"] != result["provenance"]
            or result["completed_model_fits"] != 14
            or result["classification"] != "uniformly_positive_descriptive_direction"
            or any(result[key] is not False for key in (
                "age_collection_day_separable", "confirmatory_evidence",
                "inferential_intervals_or_p_values", "strict_cohort_screen_passed"))):
        raise ValueError("The fixed descriptive execution or interpretation differs")
    expected_outputs = {"counts-source.json", "results.json", "sample-derived.csv",
                        "cohort-summaries.csv", "model-results.csv"}
    if set(execution["output_hashes"]) != expected_outputs:
        raise ValueError("The recorded output inventory differs")
    for name, identity in execution["output_hashes"].items():
        if digest(DIRECTORY / name) != identity:
            raise ValueError(f"Saved output differs from its execution hash: {name}")

    points = [row for row in csv_rows("sample-derived.csv") if row["set_id"] == "full"]
    means = csv_rows("cohort-summaries.csv")
    coefficients = [row for row in csv_rows("model-results.csv") if row["term"] == AGE_TERM]
    if len(points) != 51 or len({row["animal_id"] for row in points}) != 51:
        raise ValueError("Expected all 51 full-cohort animal observations")
    saved_points = {row["animal_id"]: row for row in result["sample_derived"] if row["set_id"] == "full"}
    for row in points:
        saved = saved_points[row["animal_id"]]
        if int(row["age_months"]) != saved["age_months"] or float(row[VALUE]) != saved[VALUE]:
            raise ValueError("Individual plotting values disagree between CSV and JSON")
    saved_means = {row["age_months"]: row for row in result["cohort_summaries"]}
    if len(means) != 6 or {int(row["age_months"]) for row in means} != set(AGES):
        raise ValueError("Expected the six saved cohort means")
    for row in means:
        saved = saved_means[int(row["age_months"])]
        if int(row["sample_count"]) != saved["sample_count"] or float(row[MEAN]) != saved[MEAN]:
            raise ValueError("Saved cohort means disagree between CSV and JSON")
    fits = {row["fit_id"]: row for row in coefficients}
    inventory = {f"{set_id}.{model}" for set_id in SETS for model in MODELS}
    if len(coefficients) != 14 or set(fits) != inventory:
        raise ValueError("Expected exactly the 14 fixed age-coefficient rows")
    for saved in result["model_records"]:
        row = fits[saved["fit_id"]]
        if (row["status"] != "estimable" or saved["status"] != "estimable"
                or float(row["estimate"]) != saved["age_coefficient_per_12_months"]
                or int(row["sample_count"]) != saved["sample_count"]):
            raise ValueError("Saved point estimates disagree between CSV and JSON")
    inputs = [DIRECTORY / name for name in sorted(expected_outputs)]
    inputs += [DIRECTORY / "execution.json", DIRECTORY / "plan.md", DIRECTORY / "protocol.json"]
    return result, points, saved_means, fits, inputs


def render(points, means, fits):
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 11,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": "#52606b", "ytick.color": "#52606b",
        "axes.edgecolor": "#b8c2ca", "savefig.facecolor": "white",
    })
    fig = plt.figure(figsize=(16, 8), dpi=150, facecolor="white")
    data_ax = fig.add_axes([0.075, 0.255, 0.37, 0.50])
    model_ax = fig.add_axes([0.635, 0.255, 0.34, 0.50])
    fig.text(0.055, 0.955, "GSE314817 | descriptive age / collection-cohort associations",
             fontsize=19, weight="bold", va="top")
    fig.text(0.055, 0.895,
             "51 male liver animals across six cohorts  ·  All 14 fixed age coefficients are positive",
             fontsize=12.5)
    fig.text(0.075, 0.825, "A  Full-cohort Cd38 values", fontsize=14, weight="bold")
    fig.text(0.635, 0.825, "B  Fourteen saved point estimates", fontsize=14, weight="bold")

    data_ax.scatter([int(row["age_months"]) for row in points],
                    [float(row[VALUE]) for row in points],
                    color=BLUE, s=32, alpha=0.55, edgecolors="white", linewidths=0.4,
                    label="Individual animal", zorder=2)
    data_ax.scatter(AGES, [means[age][MEAN] for age in AGES],
                    color=INK, marker="D", s=55, edgecolors="white", linewidths=0.6,
                    label="Saved cohort mean", zorder=3)
    data_ax.set_xticks(AGES, [f"{age}\n(n={means[age]['sample_count']})" for age in AGES])
    data_ax.set_xlim(4, 29)
    data_ax.set_xlabel("Age / collection cohort (months)", labelpad=10)
    data_ax.set_ylabel("log₂(1 + normalized count estimate)", labelpad=10)
    data_ax.grid(axis="y", color="#e3e8ec", linewidth=0.8)
    data_ax.set_axisbelow(True)
    data_ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=2,
                   frameon=False, fontsize=10, borderaxespad=0, handletextpad=0.5)

    y_positions = np.arange(6, -1, -1, dtype=float)
    model_ax.axhspan(5.64, 6.36, color="#f0f4f7", zorder=0)
    for model, color, marker, offset, label in (
        ("age_only", BLUE, "o", 0.13, "Age only"),
        ("age_plus_both_markers", RUST, "D", -0.13, "Age + Adgre1 + Csf1r"),
    ):
        values = [float(fits[f"{set_id}.{model}"]["estimate"]) for set_id in SETS]
        positions = y_positions + offset
        model_ax.scatter(values, positions, color=color, marker=marker, s=42,
                         edgecolors="white", linewidths=0.4, label=label, zorder=3)
        for value, position in zip(values, positions):
            model_ax.annotate(f"{value:.3f}", (value, position), xytext=(7, 0),
                              textcoords="offset points", va="center", color=color, fontsize=9.4)
    labels = ["Full cohort (n=51)"]
    labels += [f"Omit {age} mo (n={fits[f'omit_age_{age}.age_only']['sample_count']})" for age in AGES]
    model_ax.set_yticks(y_positions, labels)
    model_ax.tick_params(axis="y", labelsize=10.5, length=0, pad=8)
    model_ax.set_ylim(-0.6, 6.6)
    model_ax.set_xlim(-0.035, 0.875)
    model_ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8])
    model_ax.set_xlabel("Age coefficient per 12 months\n(log₂ transformed-count units)", labelpad=10)
    model_ax.axvline(0, color="#7f8e99", linestyle="--", linewidth=1, zorder=1)
    model_ax.grid(axis="x", color="#e3e8ec", linewidth=0.8)
    model_ax.set_axisbelow(True)
    model_ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=2,
                    frameon=False, fontsize=10, borderaxespad=0, handletextpad=0.5,
                    columnspacing=1.2)

    fig.text(0.055, 0.108,
             "Descriptive only: age and collection day are inseparable. Marker RNA adjustment does not identify a cell-intrinsic effect.",
             fontsize=11, weight="medium")
    fig.text(0.055, 0.066,
             "Each omitted-age row re-estimates normalization. Deletion fits are sensitivity checks; no uncertainty intervals are shown.",
             fontsize=10.5)
    fig.text(0.055, 0.026,
             "Source: GSE314817 · symbol-aggregated supplied count estimates · frozen v1.1 · plotted values and means read from saved outputs",
             fontsize=9.5, color="#586873")
    image = io.BytesIO()
    fig.savefig(image, format="png", dpi=150, bbox_inches=None, metadata={
        "Title": "GSE314817 descriptive age / collection-cohort associations",
        "Description": "Saved animal observations, six saved cohort means, and fourteen fixed OLS age-coefficient points. Age and collection day are confounded. No inferential intervals or new fits.",
        "Copyright": "OpenHypothesis contributors, CC BY 4.0; source data retain their own terms",
    })
    plt.close(fig)
    return image.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Re-render in memory and compare both artifacts without writing")
    args = parser.parse_args()
    result, points, means, fits, inputs = load_saved_outputs()
    png = render(points, means, fits)
    width, height = struct.unpack(">II", png[16:24])
    if (width, height) != (2400, 1200):
        raise ValueError("Unexpected figure dimensions")
    output = DIRECTORY / "descriptive.png"
    font = Path(font_manager.findfont(font_manager.FontProperties(family="DejaVu Sans"), fallback_to_default=False))
    manifest = {
        "schema_version": 1, "analysis_id": ANALYSIS_ID,
        "generator": GENERATOR, "generator_sha256": digest(Path(__file__))["sha256"],
        "command": ["python3", GENERATOR], "verification_command": ["python3", GENERATOR, "--verify"],
        "public_freeze_commit": FREEZE,
        "runtime": {"python": platform.python_version(), "matplotlib": matplotlib.__version__,
                    "numpy": np.__version__, "pillow": PIL.__version__, "freetype": ft2font.__freetype_version__,
                    "backend": matplotlib.get_backend(), "font": font.name, "font_sha256": digest(font)["sha256"]},
        "figure_license": "CC-BY-4.0 for original plot; source data retain their own terms",
        "new_inferential_fits_performed": False, "new_normalization_performed": False,
        "new_summary_statistics_calculated": False, "uncertainty_intervals_displayed": False,
        "raw_expression_matrix_accessed": False,
        "plotted_records": {"full_cohort_animals": 51, "saved_cohort_means": 6, "fixed_age_coefficients": 14,
                            "horizontal_jitter": False, "displayed_coefficient_decimal_places": 3},
        "upstream_source_identity": result["counts_source"]["identity"],
        "inputs": [{"path": path.relative_to(ROOT).as_posix(), **digest(path)} for path in inputs],
        "outputs": [{"path": output.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(png).hexdigest(),
                     "bytes": len(png), "media_type": "image/png", "width": width, "height": height}],
    }
    text = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    provenance = DIRECTORY / "figure-provenance.json"
    if args.verify:
        if output.read_bytes() != png or provenance.read_text() != text:
            raise ValueError("The figure or provenance differs from the in-memory replay")
        print("GSE314817 descriptive figure verified byte-for-byte; recorded files unchanged")
    else:
        output.write_bytes(png)
        provenance.write_text(text, encoding="utf-8")
        print(f"Saved {output.relative_to(ROOT)} ({width} x {height}) and figure-provenance.json")


if __name__ == "__main__":
    main()
