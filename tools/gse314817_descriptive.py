#!/usr/bin/env python3
"""Execute the frozen GSE314817 age/collection-cohort description.

Only the two specified ordinary least-squares point fits and their six whole-
age-cohort deletions are computed. No confidence intervals or p-values are
computed. A public plan/protocol/sample-map freeze is required before input
acquisition. Plain --verify is offline and read-only. Explicit
--verify --download may acquire a missing cache using the recorded compressed
checksum; recorded result and provenance files are never overwritten. Source
counts are not redistributed.
"""

import sys

sys.dont_write_bytecode = True

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import subprocess
from urllib.request import urlopen

import numpy as np
import scipy

import bulk_analysis
from bulk_analysis import (
    AnalysisError, compare_results, file_digest, json_text,
    median_ratio_size_factors, table_csv, verify_artifacts,
)


ROOT = Path(__file__).resolve().parents[1]
ANALYSIS_DIR = ROOT / "research/analyses/OH-0002/gse314817-descriptive"
SOURCE_FILENAME = "GSE314817_mouse_raw_counts_wo_muscle.txt.gz"
SOURCE_URL = (
    "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE314nnn/GSE314817/suppl/"
    + SOURCE_FILENAME
)
GENES = ("Cd38", "Adgre1", "Csf1r")
MODELS = ("age_only", "age_plus_both_markers")
AGES = (6, 12, 18, 21, 24, 27)
AGE_TERM = "age_per_12_months"
MAX_EXACT_INTEGER = 2**53 - 1
MEASUREMENT = "symbol_aggregated_supplied_raw_counts"
EVIDENCE_ROLE = "independent_age_collection_cohort_description"
VERIFY_ATOL, VERIFY_RTOL = 1e-10, 1e-9
SAMPLE_FIELDS = (
    "matrix_column", "geo_accession", "biosample", "sra_experiment",
    "animal_id", "age_months", "sex", "strain", "tissue",
)
OUTPUT_NAMES = (
    "results.json", "sample-derived.csv", "cohort-summaries.csv",
    "model-results.csv", "counts-source.json", "execution.json",
)
PROJECT_DEPENDENCIES = (
    "bulk_analysis.py", "bulk_metadata.py", "bulk_format.py", "tms_metadata.py",
)
NUMBER_PATTERN = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def check_freeze(commit, protocol_path, plan_path, samples_path, root=ROOT):
    """Check exact local bytes; the caller attests that the commit is public."""
    if re.fullmatch(r"[0-9a-f]{40}", commit or "") is None:
        raise AnalysisError("freeze_commit", "A full 40-character public freeze commit is required")
    for item in (protocol_path, plan_path, samples_path):
        path = Path(item)
        try:
            relative = path.resolve().relative_to(Path(root).resolve()).as_posix()
            frozen = subprocess.check_output(
                ["git", "show", f"{commit}:{relative}"], cwd=root, stderr=subprocess.PIPE
            )
            current = path.read_bytes()
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            raise AnalysisError("freeze_commit", f"Cannot recover frozen document {path}") from error
        if frozen != current:
            raise AnalysisError("freeze_changed", f"{relative} differs from the public freeze")


def validate_protocol(protocol):
    """This engine implements one finite protocol, not a model-search interface."""
    required = {
        "schema_version": 1, "analysis_id": "OH-0002-GSE314817-descriptive-v1.0",
        "hypothesis": "OH-0002", "dataset": "GSE314817", "protocol_version": "1.0",
        "evidence_role": EVIDENCE_ROLE, "strict_cohort_screen_passed": False,
        "age_collection_day_separable": False, "inferential_intervals_or_p_values": False,
        "confirmatory_evidence": False,
        "measurement": MEASUREMENT,
        "gene_aggregation": "sum_all_source_rows_by_exact_GeneName",
        "upstream_feature_export_identity_verified": False,
        "matrix_url": SOURCE_URL, "matrix_filename": SOURCE_FILENAME,
        "expected_matrix_bytes": 80287289,
        "header": {"first_field": "GeneName", "library_columns": 2432, "bytes": 19465,
                   "sha256": "98067c614b8480ee3c2fef15321ded88fff647ab929b2f365bccaceccecd5595"},
        "cohort": {"expected_samples": 51,
                   "expected_age_counts": {"6": 8, "12": 8, "18": 8, "21": 7, "24": 10, "27": 10},
                   "sex": "male", "strain": "C57BL/6J", "tissue": "liver"},
        "genes": list(GENES),
        "gene_name_missing_tokens": ["", "NA", "N/A", "NaN", "nan", "null", "None"],
        "excluded_prefixes": ["__", "ERCC-"],
        "excluded_prefix_policy": "stop_without_silent_exclusion",
        "max_exact_integer": MAX_EXACT_INTEGER,
        "primary_models": list(MODELS), "deletion_ages_months": list(AGES),
        "age_center_months": 6, "age_scale_months": 12,
        "minimum_reference_genes": 1000, "minimum_gene_count": 10,
        "minimum_gene_count_sample_fraction": 0.5,
        "normalization": {
            "method": "median_ratio",
            "reference_rule": "Strictly positive symbol-aggregated counts in every retained sample",
            "size_factor_rescaling": "Geometric mean one",
            "reestimate_for_every_deletion_subset": True,
        },
        "transformation": {"expression": "log2(1 + count / size_factor)", "log_base": 2, "pseudocount": 1},
        "require_all_three_transformed_targets_nonconstant": True,
        "minimum_samples": 20,
        "minimum_unique_ages": 4, "minimum_residual_df": 10,
        "max_condition_number": 1e8, "max_leverage": 1 - 1e-10,
        "numerical_zero": 1e-10, "expected_fits": 14,
        "ordered_classification": [
            {"label": "descriptive_check_infeasible", "rule": "Any full-cohort input, normalization, target-availability or model gate fails"},
            {"label": "descriptive_sensitivity_family_incomplete", "rule": "Both full-cohort models pass but any of the twelve required deletion fits is unavailable"},
            {"label": "uniformly_positive_descriptive_direction", "rule": "All fourteen required fits are estimable and every age coefficient exceeds numerical_zero"},
            {"label": "uniformly_negative_descriptive_direction", "rule": "All fourteen required fits are estimable and every age coefficient is below negative numerical_zero"},
            {"label": "mixed_or_numerically_zero_descriptive_direction", "rule": "Every other complete-family outcome"},
        ],
        "cohort_summaries": "Full-cohort n and arithmetic mean of each target's full-cohort transformed values",
        "residual_rmse": "sqrt(sum(residual^2) / n)",
        "runtime": {"python": "3.12.16", "numpy": "2.3.5", "scipy": "1.17.0"},
        "verification": {"atol": VERIFY_ATOL, "rtol": VERIFY_RTOL},
    }
    for key, expected in required.items():
        if key not in protocol or protocol[key] != expected:
            raise AnalysisError("protocol", f"Unsupported or missing frozen setting: {key}")
    if re.fullmatch(r"[0-9a-f]{64}", protocol.get("sample_map_sha256", "")) is None:
        raise AnalysisError("protocol", "An exact sample-map SHA-256 is required")


def numerical_runtime():
    return {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__}


def read_samples(path, protocol):
    if file_digest(path)["sha256"] != protocol["sample_map_sha256"]:
        raise AnalysisError("sample_map_hash", "Sample map differs from its frozen checksum")
    with Path(path).open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(SAMPLE_FIELDS):
            raise AnalysisError("sample_schema", "Sample-map fields differ from the frozen schema")
        records = list(reader)
    if len(records) != protocol["cohort"]["expected_samples"]:
        raise AnalysisError("sample_count", "Unexpected number of selected animals")
    for key in ("matrix_column", "geo_accession", "biosample", "sra_experiment", "animal_id"):
        values = [record.get(key) for record in records]
        if any(not isinstance(value, str) or not value or value != value.strip() for value in values) or len(set(values)) != len(values):
            raise AnalysisError("sample_identity", f"Missing, duplicate or ambiguous {key}")
    for record in records:
        if set(record) != set(SAMPLE_FIELDS) or any(value is None for value in record.values()):
            raise AnalysisError("sample_schema", "Inconsistent sample-map row width")
        for key, pattern in (
            ("matrix_column", r"[1-9][0-9]*"), ("animal_id", r"[1-9][0-9]*"),
            ("geo_accession", r"GSM[0-9]+"), ("biosample", r"SAMN[0-9]+"),
            ("sra_experiment", r"SRX[0-9]+"), ("age_months", r"[1-9][0-9]*"),
        ):
            if re.fullmatch(pattern, record[key]) is None:
                raise AnalysisError("sample_identifier", f"Invalid {key}")
        for key in ("sex", "strain", "tissue"):
            if record[key] != protocol["cohort"][key]:
                raise AnalysisError("sample_cohort", f"Unexpected selected {key}")
        record["age_months"] = int(record["age_months"])
    counts = dict(Counter(str(record["age_months"]) for record in records))
    if counts != protocol["cohort"]["expected_age_counts"]:
        raise AnalysisError("age_counts", "Age-group counts differ from the frozen sample map")
    return records


def acquire_matrix(path, protocol, download=False, expected_identity=None):
    """Return identity without writing a source record or replacing any cache."""
    path = Path(path)
    if not path.exists():
        if not download:
            raise AnalysisError("missing_matrix", "Cached source is missing; acquisition requires --download after the public freeze")
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.name + ".part")
        # Exclusive creation avoids destroying a concurrent or earlier attempt.
        with temporary.open("xb") as output:
            try:
                with urlopen(protocol["matrix_url"], timeout=60) as response:
                    for chunk in iter(lambda: response.read(1024 * 1024), b""):
                        output.write(chunk)
            except BaseException:
                output.close()
                temporary.unlink(missing_ok=True)
                raise
        try:
            if expected_identity is not None:
                downloaded = {"filename": protocol["matrix_filename"], "url": protocol["matrix_url"], **file_digest(temporary)}
                if downloaded != expected_identity:
                    raise AnalysisError("verification", "Downloaded compressed source bytes or SHA-256 differ from the recorded identity")
            # Link is an atomic create: an existing destination is never replaced.
            os.link(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
    identity = {"filename": protocol["matrix_filename"], "url": protocol["matrix_url"], **file_digest(path)}
    if expected_identity is not None and identity != expected_identity:
        raise AnalysisError("verification", "Exact compressed source bytes, SHA-256 or URL changed")
    return identity


def parse_count(text, line, column, maximum=MAX_EXACT_INTEGER):
    """Parse before conversion to float, so rounding cannot legalize bad input."""
    try:
        value = Decimal(text)
    except (InvalidOperation, ValueError) as error:
        raise AnalysisError("invalid_count", f"Invalid count at source row {line}, library {column}") from error
    if (not value.is_finite() or NUMBER_PATTERN.fullmatch(text) is None
            or value < 0 or value > maximum or value != value.to_integral_value()):
        raise AnalysisError("invalid_count", f"Count is not an exact nonnegative safe integer at source row {line}, library {column}")
    return int(value)


def read_matrix(path, records, protocol):
    """Validate selected cells in every row; sum every exact-name group once."""
    n = len(records)
    totals = [0] * n
    groups, multiplicities = {}, Counter()
    source_rows = 0
    maximum = protocol["max_exact_integer"]
    audit = {"validation_complete": False, "validated_source_rows": 0}
    try:
        with gzip.open(path, "rb") as handle:
            raw_header = handle.readline()
            specification = protocol["header"]
            if (len(raw_header) != specification["bytes"]
                    or hashlib.sha256(raw_header).hexdigest() != specification["sha256"]):
                raise AnalysisError("matrix_header_hash", "Header differs from the pre-outcome byte snapshot")
            header = raw_header.decode("utf-8").removesuffix("\n").removesuffix("\r").split("\t")
            if (len(header) != specification["library_columns"] + 1
                    or header[0] != specification["first_field"]
                    or any(re.fullmatch(r"[1-9][0-9]*", item) is None for item in header[1:])
                    or len(set(header[1:])) != specification["library_columns"]):
                raise AnalysisError("matrix_header", "Source header is not GeneName plus distinct bare numeric library IDs")
            positions = {column: index for index, column in enumerate(header[1:], 1)}
            columns = [record["matrix_column"] for record in records]
            if len(set(columns)) != n or any(column not in positions for column in columns):
                raise AnalysisError("matrix_samples", "Selected sample columns are missing or ambiguous")
            selected = [positions[column] for column in columns]
            for line_number, raw in enumerate(handle, 2):
                fields = raw.decode("utf-8").removesuffix("\n").removesuffix("\r").split("\t")
                if len(fields) != len(header):
                    raise AnalysisError("matrix_row_width", f"Unexpected field count at source line {line_number}")
                symbol = fields[0]
                if symbol in protocol["gene_name_missing_tokens"] or symbol != symbol.strip():
                    raise AnalysisError("gene_name", f"Missing or ambiguous exact GeneName at source line {line_number}")
                if any(symbol.startswith(prefix) for prefix in protocol["excluded_prefixes"]):
                    raise AnalysisError("unsupported_gene_row", f"Summary/spike-in identifier at source line {line_number}")
                row = [parse_count(fields[index], line_number, column, maximum)
                       for index, column in zip(selected, columns)]
                aggregate = groups.setdefault(symbol, [0] * n)
                for index, value in enumerate(row):
                    aggregate[index] += value
                    if aggregate[index] > maximum:
                        raise AnalysisError("aggregate_overflow", f"Exact GeneName aggregate exceeds the safe integer bound: {symbol}")
                    totals[index] += value
                    if totals[index] > maximum:
                        raise AnalysisError("library_total_overflow", f"Selected library total exceeds the safe integer bound: {columns[index]}")
                multiplicities[symbol] += 1
                source_rows += 1
                audit["validated_source_rows"] = source_rows
        if source_rows == 0:
            raise AnalysisError("empty_matrix", "Source contains no gene rows")
        if any(total <= 0 for total in totals):
            raise AnalysisError("zero_library", "A selected library has zero total counts")
        missing = [gene for gene in GENES if gene not in groups]
        if missing:
            raise AnalysisError("missing_targets", "Missing exact target GeneName values: " + ", ".join(missing))
        aggregated_totals = [sum(row[index] for row in groups.values()) for index in range(n)]
        if aggregated_totals != totals:
            raise AnalysisError("aggregation_totals", "Exact aggregation did not preserve library totals")
        gene_order = list(groups)
        counts = np.asarray(list(groups.values()), dtype=np.int64)
        indices = {gene: gene_order.index(gene) for gene in GENES}
        audit = {
            "validation_complete": True, "source_gene_rows": source_rows,
            "retained_gene_count": len(groups), "unique_gene_name_count": len(groups),
            "duplicated_gene_name_count": sum(value > 1 for value in multiplicities.values()),
            "gene_group_multiplicities": dict(multiplicities),
            "target_source_row_multiplicities": {gene: multiplicities[gene] for gene in GENES},
            "selected_library_columns_in_order": columns,
            "source_library_totals_in_sample_order": totals,
            "aggregated_library_totals_in_sample_order": aggregated_totals,
            "aggregation_preserves_library_totals_exactly": True,
            "gene_aggregation": protocol["gene_aggregation"],
            "header": {"bytes": len(raw_header), "sha256": hashlib.sha256(raw_header).hexdigest()},
            "count_validation_scope": "Every source row in all 51 metadata-selected libraries; other libraries are not analysis inputs.",
            "upstream_feature_export_identity_verified": False,
        }
        return counts, indices, audit
    except (AnalysisError, OSError, EOFError, UnicodeError, ValueError) as error:
        if not isinstance(error, AnalysisError):
            error = AnalysisError("matrix_read", f"Could not parse the complete compressed matrix: {error}")
        error.matrix_audit = audit
        raise error


def normalize_set(counts, gene_indices, protocol):
    """Re-estimate the positive reference set and factors for this sample set."""
    minimum_samples = math.ceil(counts.shape[1] * protocol["minimum_gene_count_sample_fraction"])
    depth = {}
    for gene in GENES:
        values = counts[gene_indices[gene]]
        passing = int(np.count_nonzero(values >= protocol["minimum_gene_count"]))
        depth[gene] = {"minimum_count": protocol["minimum_gene_count"],
                       "required_samples": minimum_samples, "passing_samples": passing,
                       "passes": passing >= minimum_samples}
    if not all(item["passes"] for item in depth.values()):
        error = AnalysisError("target_availability", "A fixed target has fewer than 10 counts in at least half of the included animals")
        error.count_depth = depth
        raise error
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            factors, references = median_ratio_size_factors(counts, protocol["minimum_reference_genes"])
            if np.any(~np.isfinite(factors)) or np.any(factors <= 0):
                raise AnalysisError("size_factors", "Nonfinite or nonpositive re-estimated factor")
            transformed = {gene: np.log2(1 + counts[gene_indices[gene]].astype(float) / factors) for gene in GENES}
        for gene, values in transformed.items():
            if np.any(~np.isfinite(values)):
                raise AnalysisError("nonfinite_target", f"Nonfinite transformed target: {gene}")
            if np.ptp(values) == 0:
                raise AnalysisError("constant_target", f"Constant transformed target: {gene}")
    except (FloatingPointError, OverflowError, np.linalg.LinAlgError) as error:
        raise AnalysisError("normalization_nonfinite", "Normalization did not produce finite numeric values") from error
    return transformed, factors, {"status": "available", "method": "median_ratio_reestimated_in_fit_set",
                                  "all_positive_reference_genes": references, "target_count_depth": depth}


def fit_point_ols(y, design, terms, ages, protocol):
    """SVD OLS point estimates; no inferential or resampling operation."""
    y, design, ages = np.asarray(y, float), np.asarray(design, float), np.asarray(ages, float)
    if design.ndim != 2 or y.ndim != 1 or design.shape[0] != len(y) or ages.shape != y.shape or len(terms) != design.shape[1]:
        raise AnalysisError("design_shape", "Incompatible response, design or age dimensions")
    if not np.all(np.isfinite(y)) or not np.all(np.isfinite(design)) or not np.all(np.isfinite(ages)):
        raise AnalysisError("nonfinite_fit", "Nonfinite response, design or age")
    n, p = design.shape
    if n < protocol["minimum_samples"] or len(np.unique(ages)) < protocol["minimum_unique_ages"]:
        raise AnalysisError("fit_sample_size", "Fit requires at least 20 animals and four distinct ages")
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            scales = np.std(design, axis=0, ddof=0)
            scales[scales == 0] = 1.0
            scaled = design / scales
            left, singular, right = np.linalg.svd(scaled, full_matrices=False)
            tolerance = np.finfo(float).eps * max(n, p) * singular[0]
            rank = int(np.count_nonzero(singular > tolerance))
            if rank != p:
                raise AnalysisError("rank_deficient", "The fixed design is not full column rank")
            df = n - rank
            if df < protocol["minimum_residual_df"]:
                raise AnalysisError("residual_df", "Fit has fewer than 10 residual degrees of freedom")
            condition = float(singular[0] / singular[-1])
            if not math.isfinite(condition) or condition > protocol["max_condition_number"]:
                raise AnalysisError("condition_number", "Scaled, uncentered design exceeds condition-number limit")
            leverage = np.sum(left[:, :rank] ** 2, axis=1)
            if np.any(~np.isfinite(leverage)) or float(leverage.max()) >= protocol["max_leverage"]:
                raise AnalysisError("leverage", "Fit reaches the prespecified maximum leverage limit")
            scaled_coefficients = right.T @ ((left.T @ y) / singular)
            coefficients = scaled_coefficients / scales
            residuals = y - design @ coefficients
            rmse = float(np.sqrt(np.dot(residuals, residuals) / n))
            if not np.all(np.isfinite(coefficients)) or not math.isfinite(rmse):
                raise AnalysisError("nonfinite_fit", "Nonfinite OLS estimate or residual RMSE")
    except (FloatingPointError, OverflowError, np.linalg.LinAlgError) as error:
        raise AnalysisError("nonfinite_fit", "SVD OLS could not produce a finite fit") from error
    return {
        "status": "estimable", "sample_count": n, "unique_age_count": len(np.unique(ages)),
        "rank": rank, "residual_df": df, "residual_rmse": rmse,
        "residual_rmse_denominator": "n", "condition_number": condition,
        "condition_scaling": "nonconstant columns divided by population SD without centering",
        "leverage_minimum": float(leverage.min()), "leverage_maximum": float(leverage.max()),
        "coefficients": [{"term": term, "estimate": float(value)} for term, value in zip(terms, coefficients)],
        "age_coefficient_per_12_months": float(coefficients[terms.index(AGE_TERM)]),
    }


def fit_specifications(records, protocol):
    sets = [("full", None, list(range(len(records))))]
    sets.extend((f"omit_age_{age}", age, [i for i, record in enumerate(records) if record["age_months"] != age])
                for age in protocol["deletion_ages_months"])
    return sets


def unavailable_fit(set_id, omitted, model, count, code, reason):
    return {"fit_id": f"{set_id}.{model}", "set_id": set_id, "model": model,
            "omitted_age_months": omitted, "family": "full_cohort" if omitted is None else "leave_whole_age_cohort_out",
            "sample_count": count, "status": "unavailable", "failure_code": code,
            "failure_reason": reason, "coefficients": [], "age_coefficient_per_12_months": None}


def base_result(protocol, records):
    return {
        "schema_version": 1, "analysis_id": protocol["analysis_id"], "hypothesis": "OH-0002",
        "dataset": "GSE314817", "protocol_version": protocol["protocol_version"], "editorial_status": "draft",
        "evidence_role": EVIDENCE_ROLE, "measurement": MEASUREMENT,
        "gene_aggregation": protocol["gene_aggregation"], "upstream_feature_export_identity_verified": False,
        "strict_cohort_screen_passed": False, "age_collection_day_separable": False,
        "inferential_intervals_or_p_values": False, "confirmatory_evidence": False,
        "sample_count": len(records),
        "expected_model_records": protocol["expected_fits"], "model_records": [],
        "normalization_sets": [], "sample_derived": [], "cohort_summaries": [],
    }


def direction(values, zero):
    if all(value > zero for value in values):
        return "positive"
    if all(value < -zero for value in values):
        return "negative"
    return "mixed_or_numerically_zero"


def classify(fits, protocol):
    full = [fit for fit in fits if fit["set_id"] == "full"]
    deletion = [fit for fit in fits if fit["set_id"] != "full"]
    expected_full = {("full", model) for model in MODELS}
    expected_deletions = {(f"omit_age_{age}", model) for age in protocol["deletion_ages_months"] for model in MODELS}
    full_keys = {(fit["set_id"], fit["model"]) for fit in full}
    deletion_keys = {(fit["set_id"], fit["model"]) for fit in deletion}
    if len(full) != 2 or full_keys != expected_full or any(fit["status"] != "estimable" for fit in full):
        return "descriptive_check_infeasible", "A full-cohort input, normalization, target-availability or model gate failed"
    if (len(fits) != protocol["expected_fits"] or len(deletion) != 12 or deletion_keys != expected_deletions
            or any(fit["status"] != "estimable" for fit in deletion)):
        return "descriptive_sensitivity_family_incomplete", "At least one required whole-age-cohort deletion fit is unavailable"
    label = direction([fit["age_coefficient_per_12_months"] for fit in fits], protocol["numerical_zero"])
    if label in ("positive", "negative"):
        return f"uniformly_{label}_descriptive_direction", "All 14 fixed age coefficients have this direction outside the numerical-zero band"
    return "mixed_or_numerically_zero_descriptive_direction", "The complete fixed family contains a numerical zero or direction disagreement"


def model_summaries(fits, protocol):
    summaries = {}
    for model in MODELS:
        family = [fit for fit in fits if fit["model"] == model]
        full = next((fit for fit in family if fit["set_id"] == "full"), None)
        deletions = [fit["age_coefficient_per_12_months"] for fit in family
                     if fit["set_id"] != "full" and fit["status"] == "estimable"]
        expected_sets = {"full", *[f"omit_age_{age}" for age in protocol["deletion_ages_months"]]}
        complete = (len(family) == 7 and {fit["set_id"] for fit in family} == expected_sets
                    and all(fit["status"] == "estimable" for fit in family))
        full_value = full["age_coefficient_per_12_months"] if full and full["status"] == "estimable" else None
        summaries[model] = {
            "full_cohort_status": full["status"] if full else "unavailable",
            "full_cohort_age_coefficient_per_12_months": full_value,
            "full_cohort_direction": direction([full_value], protocol["numerical_zero"]) if full_value is not None else "unavailable",
            "completed_deletion_fits": len(deletions), "required_deletion_fits": 6,
            "deletion_age_coefficient_minimum": min(deletions) if deletions else None,
            "deletion_age_coefficient_maximum": max(deletions) if deletions else None,
            "sensitivity_family_status": "complete" if complete else "incomplete",
            "complete_family_direction": direction([full_value, *deletions], protocol["numerical_zero"]) if complete else "unavailable",
            "range_interpretation": "observed sensitivity range; overlapping deletions, not an uncertainty interval",
        }
    return summaries


def finalize_result(result, protocol):
    result["classification"], result["classification_reason"] = classify(result["model_records"], protocol)
    result["completed_model_fits"] = sum(fit["status"] == "estimable" for fit in result["model_records"])
    result["model_specific_summaries"] = model_summaries(result["model_records"], protocol)
    return result


def failure_result(error, records, protocol):
    result = base_result(protocol, records)
    result["failure_code"], result["failure_reason"] = error.code, str(error)
    if hasattr(error, "matrix_audit"):
        result["source_schema"] = error.matrix_audit
    for set_id, omitted, subset in fit_specifications(records, protocol):
        for model in MODELS:
            result["model_records"].append(unavailable_fit(set_id, omitted, model, len(subset), error.code, str(error)))
    return finalize_result(result, protocol)


def run_analysis(counts, records, gene_indices, protocol):
    result = base_result(protocol, records)
    counts = np.asarray(counts)
    if (counts.ndim != 2 or counts.shape[1] != len(records) or np.any(~np.isfinite(counts))
            or np.any(counts < 0) or np.any(counts != np.floor(counts))
            or any(gene not in gene_indices for gene in GENES)):
        return failure_result(AnalysisError("analysis_input", "Invalid selected count matrix or fixed target indices"), records, protocol)
    full_failed = False
    totals = counts.sum(axis=0)
    if np.any(totals <= 0) or np.any(totals > protocol["max_exact_integer"]):
        return failure_result(AnalysisError("library_total", "Nonpositive or unsafe selected library total"), records, protocol)
    for set_id, omitted, subset in fit_specifications(records, protocol):
        metadata = {"set_id": set_id, "omitted_age_months": omitted, "sample_count": len(subset)}
        if full_failed:
            reason = "Full-cohort gate failed; no replacement analysis is attempted"
            result["normalization_sets"].append(metadata | {"status": "unavailable", "failure_code": "full_cohort_gate_failed", "failure_reason": reason})
            for model in MODELS:
                result["model_records"].append(unavailable_fit(set_id, omitted, model, len(subset), "full_cohort_gate_failed", reason))
            continue
        transformed, factors = None, None
        try:
            transformed, factors, normalization = normalize_set(counts[:, subset], gene_indices, protocol)
            result["normalization_sets"].append(metadata | normalization)
        except AnalysisError as error:
            failure = metadata | {"status": "unavailable", "failure_code": error.code, "failure_reason": str(error)}
            if hasattr(error, "count_depth"):
                failure["target_count_depth"] = error.count_depth
            result["normalization_sets"].append(failure)
            for model in MODELS:
                result["model_records"].append(unavailable_fit(set_id, omitted, model, len(subset), error.code, str(error)))
        for position, original in enumerate(subset):
            record = dict(records[original])
            record.update({"set_id": set_id, "omitted_age_months": omitted,
                           AGE_TERM: (record["age_months"] - protocol["age_center_months"]) / protocol["age_scale_months"],
                           "library_total_count": int(totals[original]),
                           "median_ratio_size_factor": float(factors[position]) if factors is not None else None})
            for gene in GENES:
                record[f"{gene}_raw_count"] = int(counts[gene_indices[gene], original])
                record[f"{gene}_log2_normalized_plus_one"] = float(transformed[gene][position]) if transformed is not None else None
            result["sample_derived"].append(record)
        if transformed is not None:
            ages = np.asarray([records[i]["age_months"] for i in subset], dtype=float)
            age_column = (ages - protocol["age_center_months"]) / protocol["age_scale_months"]
            for model in MODELS:
                columns, terms = [np.ones(len(subset)), age_column], ["intercept", AGE_TERM]
                if model == "age_plus_both_markers":
                    for gene in ("Adgre1", "Csf1r"):
                        columns.append(transformed[gene])
                        terms.append(f"log2_{gene}")
                fit = unavailable_fit(set_id, omitted, model, len(subset), "unattempted", "")
                try:
                    fitted = fit_point_ols(transformed["Cd38"], np.column_stack(columns), terms, ages, protocol)
                    fit.pop("failure_code")
                    fit.pop("failure_reason")
                    fit.update(fitted)
                except AnalysisError as error:
                    fit["failure_code"], fit["failure_reason"] = error.code, str(error)
                result["model_records"].append(fit)
            if omitted is None:
                for age in protocol["deletion_ages_months"]:
                    mask = ages == age
                    summary = {"age_months": age, "sample_count": int(mask.sum())}
                    summary.update({f"{gene}_mean_log2_normalized_plus_one": float(transformed[gene][mask].mean()) for gene in GENES})
                    result["cohort_summaries"].append(summary)
        if omitted is None:
            full_failed = any(fit["status"] != "estimable" for fit in result["model_records"])
    return finalize_result(result, protocol)


def artifacts(result):
    sample_fields = ["set_id", "omitted_age_months", *SAMPLE_FIELDS, AGE_TERM, "library_total_count", "median_ratio_size_factor"]
    for gene in GENES:
        sample_fields.extend((f"{gene}_raw_count", f"{gene}_log2_normalized_plus_one"))
    cohort_fields = ["age_months", "sample_count", *[f"{gene}_mean_log2_normalized_plus_one" for gene in GENES]]
    model_fields = ["fit_id", "set_id", "model", "omitted_age_months", "family", "status", "sample_count", "unique_age_count", "rank", "residual_df",
                    "residual_rmse", "residual_rmse_denominator", "condition_number", "leverage_minimum", "leverage_maximum",
                    "age_coefficient_per_12_months", "term", "estimate", "failure_code", "failure_reason"]
    model_rows = []
    for fit in result["model_records"]:
        common = {key: fit[key] for key in model_fields if key in fit}
        if fit["status"] == "estimable":
            model_rows.extend(common | coefficient for coefficient in fit["coefficients"])
        else:
            model_rows.append(common)
    return {"results.json": json_text(result),
            "sample-derived.csv": table_csv(result["sample_derived"], sample_fields),
            "cohort-summaries.csv": table_csv(result["cohort_summaries"], cohort_fields),
            "model-results.csv": table_csv(model_rows, model_fields)}


def provenance(commit, protocol_path, plan_path, samples_path):
    return {
        "public_freeze_commit": commit,
        "public_freeze_url": f"https://github.com/streamentry/OpenHypothesis/commit/{commit}",
        "protocol": file_digest(protocol_path), "plan": file_digest(plan_path), "sample_map": file_digest(samples_path),
        "engine": {"filename": "tools/gse314817_descriptive.py", **file_digest(Path(__file__))},
        "project_dependencies": {f"tools/{name}": file_digest(Path(bulk_analysis.__file__).parent / name) for name in PROJECT_DEPENDENCIES},
        "numerical_runtime": numerical_runtime(),
        "verification_tolerances": {"atol": VERIFY_ATOL, "rtol": VERIFY_RTOL},
    }


def ensure_new_outputs(output_dir):
    existing = [name for name in OUTPUT_NAMES if (Path(output_dir) / name).exists()]
    if existing:
        raise AnalysisError("existing_outputs", "Recorded outputs are immutable; use --verify or a new directory: " + ", ".join(existing))


def read_recorded_execution(output_dir):
    output_dir = Path(output_dir)
    execution = json.loads((output_dir / "execution.json").read_text())
    hashes = execution.get("output_hashes", {})
    if set(hashes) != set(OUTPUT_NAMES) - {"execution.json"}:
        raise AnalysisError("verification", "Recorded output inventory differs from the fixed five artifacts")
    for name, expected in hashes.items():
        if file_digest(output_dir / name) != expected:
            raise AnalysisError("verification", f"Recorded output checksum changed: {name}")
    for key in ("strict_cohort_screen_passed", "inferential_intervals_or_p_values", "confirmatory_evidence", "upstream_matrix_redistributed"):
        if execution.get(key) is not False:
            raise AnalysisError("verification", f"Recorded interpretation invariant changed: {key}")
    command = execution.get("command")
    if (not isinstance(command, list) or not all(isinstance(part, str) for part in command)
            or command[:2] != ["python3", "tools/gse314817_descriptive.py"]):
        raise AnalysisError("verification", "Execution is missing its original reproducible command")
    try:
        original_args = argument_parser().parse_args(command[2:])
    except SystemExit as error:
        raise AnalysisError("verification", "Recorded original command cannot be parsed") from error
    if original_args.verify or original_args.freeze_commit != execution.get("provenance", {}).get("public_freeze_commit"):
        raise AnalysisError("verification", "Recorded original command has the wrong freeze or requests verification")
    return execution


def argument_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, default=ANALYSIS_DIR / "protocol.json")
    parser.add_argument("--plan", type=Path, default=ANALYSIS_DIR / "plan.md")
    parser.add_argument("--samples", type=Path, default=ANALYSIS_DIR / "samples.csv")
    parser.add_argument("--matrix", type=Path, default=ROOT / "data/raw/GSE314817" / SOURCE_FILENAME)
    parser.add_argument("--output-dir", type=Path, default=ANALYSIS_DIR)
    parser.add_argument("--freeze-commit", required=True)
    parser.add_argument("--download", action="store_true", help="Acquire a missing source cache; with --verify, require the recorded compressed checksum")
    parser.add_argument("--verify", action="store_true", help="Replay without changing recorded outputs; offline unless --download is also explicit")
    return parser


def main(argv=None):
    args = argument_parser().parse_args(argv)
    check_freeze(args.freeze_commit, args.protocol, args.plan, args.samples)
    protocol = json.loads(args.protocol.read_text())
    validate_protocol(protocol)
    prior = read_recorded_execution(args.output_dir) if args.verify else None
    if not args.verify:
        ensure_new_outputs(args.output_dir)
    if numerical_runtime() != protocol["runtime"]:
        raise AnalysisError("runtime", "Runtime differs from the frozen Python/NumPy/SciPy versions")
    identity = provenance(args.freeze_commit, args.protocol, args.plan, args.samples)
    if args.verify and prior.get("provenance") != identity:
        raise AnalysisError("verification", "Exact source-document, code, freeze or runtime provenance changed")
    records, source_identity = [], None
    source = {"schema_version": 1, "dataset": "GSE314817", "expected_matrix_bytes": protocol["expected_matrix_bytes"],
              "matrix_url": protocol["matrix_url"], "status": "unavailable", "identity": None,
              "upstream_feature_export_identity_verified": False, "upstream_matrix_redistributed": False}
    expected_source = json.loads((args.output_dir / "counts-source.json").read_text()) if args.verify else None
    # Verify source bytes before any expression parsing, independently of numeric tolerances.
    if args.verify:
        expected_identity = expected_source.get("identity")
        if expected_identity is not None:
            if (set(expected_identity) != {"filename", "url", "bytes", "sha256"}
                    or expected_identity["filename"] != protocol["matrix_filename"]
                    or expected_identity["url"] != protocol["matrix_url"]
                    or type(expected_identity["bytes"]) is not int or expected_identity["bytes"] <= 0
                    or re.fullmatch(r"[0-9a-f]{64}", expected_identity.get("sha256", "")) is None):
                raise AnalysisError("verification", "Recorded source identity is not a complete fixed URL, byte count and SHA-256")
            acquire_matrix(args.matrix, protocol, download=args.download, expected_identity=expected_identity)
        elif args.download:
            raise AnalysisError("verification", "Verification acquisition requires a recorded source checksum")
        elif args.matrix.exists():
            raise AnalysisError("verification", "A source appeared after the recorded unavailable-source execution")
    # Missing-cache and transport failures are technical non-runs, so they do
    # not occupy the immutable result paths with a scientific failure record.
    source_identity = acquire_matrix(args.matrix, protocol, download=args.download and not args.verify,
                                     expected_identity=expected_source.get("identity") if args.verify else None)
    source.update({"identity": source_identity, "status": "available"})
    try:
        records = read_samples(args.samples, protocol)
        if source_identity["bytes"] != protocol["expected_matrix_bytes"]:
            source["status"] = "invalid"
            raise AnalysisError("matrix_size", "Compressed matrix size differs from the pre-outcome snapshot")
        counts, gene_indices, schema = read_matrix(args.matrix, records, protocol)
        result = run_analysis(counts, records, gene_indices, protocol)
        result["source_schema"] = schema
    except (AnalysisError, OSError, EOFError, ValueError, FloatingPointError, OverflowError, np.linalg.LinAlgError) as error:
        if not isinstance(error, AnalysisError):
            error = AnalysisError("execution_input", f"Input or numerical execution stopped: {error}")
        if source_identity is None or source["status"] != "available":
            source.update({"failure_code": error.code, "failure_reason": str(error)})
        result = failure_result(error, records, protocol)
    result["provenance"] = identity
    result["counts_source"] = source
    generated = artifacts(result)
    if args.verify:
        if expected_source != source or prior.get("classification") != result["classification"]:
            raise AnalysisError("verification", "Source record or descriptive classification changed")
        verify_artifacts(args.output_dir, generated)
        compare_results(prior.get("completed_model_fits"), result["completed_model_fits"], "completed_model_fits", VERIFY_ATOL, VERIFY_RTOL)
        print(f"GSE314817 descriptive check verified read-only: {result['classification']}")
    else:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        generated["counts-source.json"] = json_text(source)
        for name, text in generated.items():
            with (args.output_dir / name).open("x", encoding="utf-8", newline="") as handle:
                handle.write(text)
        command_arguments = sys.argv[1:] if argv is None else argv
        execution = {
            "executed_at_utc": datetime.now(timezone.utc).isoformat(),
            "command": ["python3", "tools/gse314817_descriptive.py", *command_arguments],
            "platform": platform.platform(), "provenance": identity,
            "classification": result["classification"], "completed_model_fits": result["completed_model_fits"],
            "output_hashes": {name: file_digest(args.output_dir / name) for name in generated},
            "strict_cohort_screen_passed": False, "inferential_intervals_or_p_values": False,
            "confirmatory_evidence": False, "upstream_matrix_redistributed": False,
        }
        with (args.output_dir / "execution.json").open("x", encoding="utf-8", newline="") as handle:
            handle.write(json_text(execution))
        print(f"GSE314817 descriptive check recorded: {result['classification']}; {result['completed_model_fits']} estimable fits")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AnalysisError, OSError, ValueError, KeyError) as error:
        print(f"GSE314817 descriptive check failed: {error}", file=sys.stderr)
        sys.exit(1)
