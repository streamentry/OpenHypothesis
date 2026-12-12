#!/usr/bin/env python3
"""Create publication figures from saved results; performs no new inference.

Software: MIT. Original figures: CC BY 4.0, OpenHypothesis contributors.
Third-party source data retain their own terms. Raw matrices are not embedded.
"""

import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "research/analyses/OH-0002"
NAVY, RUST, TEAL = "#254e70", "#a34e34", "#30817d"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.labelcolor": "#25323d", "text.color": "#25323d",
    "xtick.color": "#52606b", "ytick.color": "#52606b",
    "axes.edgecolor": "#b7bfc5", "axes.titleweight": "bold",
    "savefig.facecolor": "white", "svg.hashsalt": "OpenHypothesis-OH-0002-v1",
})


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(fig, stem, description):
    outputs = []
    for suffix in ("png", "svg"):
        path = stem.with_suffix("." + suffix)
        if suffix == "png":
            metadata = {"Title": stem.name, "Description": description,
                        "Copyright": "OpenHypothesis contributors, CC BY 4.0"}
        else:
            metadata = {"Title": stem.name, "Description": description, "Date": None,
                        "Creator": "OpenHypothesis contributors", "Rights": "CC BY 4.0"}
        fig.savefig(path, dpi=180, metadata=metadata)
        if suffix == "svg":
            # Matplotlib emits insignificant trailing spaces inside path data.
            # Normalize them so generated text artifacts pass repository checks.
            path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
        outputs.append({"path": path.relative_to(ROOT).as_posix(), "sha256": digest(path)})
    plt.close(fig)
    return outputs


def jitter(ages):
    result = np.asarray(ages, dtype=float).copy()
    for age in sorted(set(ages)):
        indices = np.flatnonzero(np.asarray(ages) == age)
        result[indices] += np.linspace(-0.22, 0.22, len(indices))
    return result


def library_depth(result):
    rows = result["sample_derived"]
    ages = [row["age_months"] for row in rows]
    totals = np.asarray([row["gene_assigned_count_total"] for row in rows])
    x = jitter(ages)
    fig, ax = plt.subplots(figsize=(10.6, 5.8))
    fig.subplots_adjust(left=0.10, right=0.97, top=0.80, bottom=0.20)
    fig.suptitle("The original 35-sample analysis stopped at normalization", x=0.10, ha="left", y=0.97, fontsize=16, weight="bold")
    fig.text(0.10, 0.89, "GSE132040 | 10 all-positive reference rows; the frozen minimum was 1,000", fontsize=11)
    adequate = totals >= 4_000_000
    ax.scatter(x[adequate], totals[adequate], c=NAVY, s=46, edgecolors="white", linewidths=0.6, label="33 libraries at or above 4M")
    ax.scatter(x[~adequate], totals[~adequate], c=RUST, s=70, marker="X", label="Two libraries below 4M")
    ax.axhline(4_000_000, color="#7b858d", linestyle="--", linewidth=1)
    for i, row in enumerate(rows):
        if totals[i] < 4_000_000:
            ax.annotate(f"{row['source_name']}: {totals[i]:,}", (x[i], totals[i]),
                        xytext=(8, 14), textcoords="offset points", color=RUST, fontsize=10)
    ax.set_yscale("log")
    ax.set(xlabel="Age (months)", ylabel="Mouse gene-symbol assigned counts (log scale)", xticks=sorted(set(ages)))
    ax.grid(axis="y", alpha=0.18)
    ax.legend(loc="lower left", frameon=False)
    fig.text(0.10, 0.08, "The 4M line is the separately declared exploratory threshold, not the original authors' mapped-read filter.", fontsize=9)
    fig.text(0.10, 0.04, "All 35 specimens remained in the original run. Horizontal jitter separates observations at the same age.", fontsize=9)
    return save(fig, DIRECTORY / "library-depth", "Original frozen normalization failure and assigned-count library quality. No biological coefficient was estimated.")


def fit_label(fit):
    labels = {
        "primary": "Primary", "S1_cpm": "CPM", "S2_single_markers": "Single marker",
        "S3_no_plate": "Without plate", "S4_housing_indicator": "Housing step",
        "S5_high_assigned_depth": "High depth", "S6_age_3_to_18": "Ages 3–18",
        "R1_single_markers": "Single marker", "R2_age_3_to_20": "Ages 3–20",
    }
    markers = fit.get("markers", [])
    model = "both markers" if len(markers) == 2 else markers[0] if markers else "age model"
    return f"{labels.get(fit['family'], fit['family'])}: {model}"


def association(folder, supplied=False):
    source = folder / "results.json"
    result = json.loads(source.read_text())
    if len(result["primary_models"]) != 2 or any(fit["status"] != "estimable" for fit in result["primary_models"]):
        raise ValueError(f"Cannot plot an association for failed primary fits: {folder}")
    rows = result["sample_derived"]
    value_key = "Cd38_log2p1_supplied" if supplied else "Cd38_log2_normalized_plus_one"
    ages = [row["age_months"] for row in rows]
    y = np.asarray([row[value_key] for row in rows])
    x = jitter(ages)
    selected = result["primary_models"] + [fit for fit in result["sensitivity_models"] if "leave_one" not in fit["family"]]
    fig, (data_ax, model_ax) = plt.subplots(1, 2, figsize=(14.2, 7.8), gridspec_kw={"width_ratios": [1.05, 1.05]})
    fig.subplots_adjust(left=0.07, right=0.98, top=0.80, bottom=0.23, wspace=0.80)
    title = "GSE291420 | supplied expression, 45 animals" if supplied else "GSE132040 | post-QC exploratory subset, 33 animals"
    qualifier = "Measurement provisional: normalization metadata conflict remains unresolved." if supplied else "Exploratory after QC and target-count access; the original primary analysis remains infeasible."
    fig.suptitle(title, x=0.07, ha="left", y=0.97, fontsize=17, weight="bold")
    fig.text(0.07, 0.91, qualifier, fontsize=10.5)
    if supplied:
        data_ax.scatter(x, y, c=NAVY, s=38, alpha=0.85, edgecolors="white", linewidths=0.5)
    else:
        for label, color in zip(("Plate1", "Plate2", "Plate3"), (NAVY, RUST, TEAL)):
            keep = np.asarray([row["sample_name_plate_label"] == label for row in rows])
            data_ax.scatter(x[keep], y[keep], c=color, s=38, alpha=0.85, edgecolors="white", linewidths=0.5, label=label)
        data_ax.legend(frameon=False, fontsize=8, loc="best", title="Literal plate labels", title_fontsize=9)
    for age in sorted(set(ages)):
        keep = np.asarray(ages) == age
        data_ax.plot([age - 0.50, age + 0.50], [np.mean(y[keep])] * 2, color="#172f42", linewidth=2.3)
    data_ax.set(title="Observed Cd38 values", xlabel="Age (months)", ylabel="log2(1 + supplied value)" if supplied else "log2(1 + median-ratio normalized count)", xticks=sorted(set(ages)))
    data_ax.grid(axis="y", alpha=0.18)
    labels = []
    for i, fit in enumerate(selected):
        labels.append(fit_label(fit))
        if fit["status"] != "estimable":
            model_ax.text(0, i, "unestimable", color=RUST, ha="center", fontsize=8)
            continue
        coef = fit["age_coefficient"]
        beta, lo, hi = coef["estimate"], coef["interval_lower"], coef["interval_upper"]
        color = RUST if fit.get("markers") else NAVY
        model_ax.errorbar(beta, i, xerr=[[beta - lo], [hi - beta]], fmt="o", color=color,
                          markersize=5, capsize=3, elinewidth=1.3)
    model_ax.set(title="Age coefficients and uncertainty", xlabel="Transformed-expression change per 12 months", yticks=range(len(labels)), yticklabels=labels)
    model_ax.invert_yaxis()
    model_ax.tick_params(axis="y", labelsize=8.4)
    model_ax.axvline(0, color="#87949d", linestyle="--", linewidth=1)
    model_ax.grid(axis="x", alpha=0.16)
    ranges = []
    loo = [fit for fit in result["sensitivity_models"] if "leave_one" in fit["family"]]
    for adjusted in (False, True):
        values = [fit["age_coefficient"]["estimate"] for fit in loo if fit["status"] == "estimable" and bool(fit.get("markers")) == adjusted]
        failed = sum(fit["status"] != "estimable" for fit in loo if bool(fit.get("markers")) == adjusted)
        label = "both markers" if adjusted else "age model"
        ranges.append(f"{label}: {min(values):.4f} to {max(values):.4f}" if values else f"{label}: unestimable")
        if failed:
            ranges[-1] += f" ({failed} failed)"
    fig.text(0.07, 0.14, "Leave-one-animal-out coefficient ranges | " + "; ".join(ranges), fontsize=9.3)
    fig.text(0.07, 0.10, "Bars: 97.5% marginal HC3/t intervals. Sensitivity intervals are descriptive. No coefficients are pooled.", fontsize=9)
    fig.text(0.07, 0.06, "Dots are individual animals; horizontal ticks are age-group means. Horizontal jitter separates tied ages.", fontsize=9)
    fig.text(0.07, 0.025, "Observational RNA associations. Marker adjustment is not a cell-count measurement or a causal experiment.", fontsize=9)
    return save(fig, folder / "association", qualifier + " Primary and prespecified sensitivity estimates read directly from saved results.")


def main():
    inputs = [DIRECTORY / "results.json", DIRECTORY / "replication/results.json", DIRECTORY / "qc-followup/results.json"]
    outputs = library_depth(json.loads(inputs[0].read_text()))
    outputs.extend(association(DIRECTORY / "replication", supplied=True))
    outputs.extend(association(DIRECTORY / "qc-followup"))
    manifest = {
        "generator": "tools/plot_bulk_results.py", "generator_sha256": digest(Path(__file__)),
        "matplotlib": matplotlib.__version__, "numpy": np.__version__,
        "figure_license": "CC-BY-4.0 for original plots; source data retain their own terms",
        "new_inferential_fits_performed": False,
        "inputs": [{"path": p.relative_to(ROOT).as_posix(), "sha256": digest(p)} for p in inputs],
        "outputs": outputs,
    }
    (DIRECTORY / "figure-provenance.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Saved {len(outputs)} publication figure artifacts from three recorded result files")


if __name__ == "__main__":
    main()
