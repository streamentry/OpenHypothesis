#!/usr/bin/env python3
"""Separate offline audit of the frozen fractional-count descriptive amendment.

No project parsing, normalization or fitting engine is imported. Exact rational
accounting of decimal literals precedes independent scalar median-ratio
normalization and pivoted-QR point fits. The original integer-gate review is
preserved; its independently written QR/comparison code is reused here as a
local source copy, not imported at runtime.
"""

import sys
sys.dont_write_bytecode = True

import argparse
from collections import Counter
import csv
from decimal import Decimal
from fractions import Fraction
import gzip
import hashlib
import json
import math
from pathlib import Path
import platform
import re
import statistics
import subprocess

import numpy as np
import scipy
from scipy.linalg import qr, solve_triangular, svdvals

from exact_fraction import NumericGate, canonical_decimal_text, checked_binary64, magnitude_gate, parse_exact

ROOT = Path(__file__).resolve().parents[5]
BASE = ROOT / "research/analyses/OH-0002/gse314817-fractional-descriptive"
GENES = ("Cd38", "Adgre1", "Csf1r")
MODELS = ("age_only", "age_plus_both_markers")
AGE_TERM = "age_per_12_months"
SAMPLE_FIELDS = ("matrix_column", "geo_accession", "biosample", "sra_experiment",
                 "animal_id", "age_months", "sex", "strain", "tissue")
OUTPUTS = ("results.json", "sample-derived.csv", "cohort-summaries.csv",
           "model-results.csv", "counts-source.json", "execution.json")
CONVERSION_CLASSES = ("source_cells", "symbol_aggregates", "library_totals")


class GateFailure(Exception):
    def __init__(self, code, detail=None):
        super().__init__(code)
        self.code = code
        self.detail = detail



def require(condition, message):
    if not condition:
        raise AssertionError(message)



def digest(path):
    sha = hashlib.sha256()
    size = 0
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            sha.update(block)
            size += len(block)
    return {"bytes": size, "sha256": sha.hexdigest()}



def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()



def samples_from_csv(path, protocol):
    require(digest(path)["sha256"] == protocol["sample_map_sha256"], "Sample-map identity")
    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        require(reader.fieldnames == list(SAMPLE_FIELDS), "Sample-map columns")
        records = list(reader)
    require(len(records) == protocol["cohort"]["expected_samples"], "Sample-map size")
    for key in SAMPLE_FIELDS[:5]:
        values = [row[key] for row in records]
        require(all(value and value.strip() == value for value in values), f"Missing identity: {key}")
        require(len(set(values)) == len(records), f"Nonunique identity: {key}")
    for row in records:
        require(set(row) == set(SAMPLE_FIELDS), "Sample-map row schema")
        row["age_months"] = int(row["age_months"])
        for field in ("sex", "strain", "tissue"):
            require(row[field] == protocol["cohort"][field], f"Cohort mismatch: {field}")
    actual = Counter(str(row["age_months"]) for row in records)
    require(actual == protocol["cohort"]["expected_age_counts"], "Age-group sizes")
    return records



def independent_fit(response, design, terms, ages, protocol):
    """Pivoted QR coefficient solution; singular values used only for gates."""
    y, x = np.asarray(response, dtype=float), np.asarray(design, dtype=float)
    n, p = x.shape
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise GateFailure("nonfinite_fit")
    if n < protocol["minimum_samples"] or len(set(ages)) < protocol["minimum_unique_ages"]:
        raise GateFailure("fit_sample_size")
    scales = np.array([math.sqrt(math.fsum((float(v) - math.fsum(column) / n) ** 2 for v in column) / n)
                       for column in x.T])
    scales[scales == 0] = 1
    scaled = x / scales
    singular = svdvals(scaled)
    rank = int(sum(value > np.finfo(float).eps * max(n, p) * singular[0] for value in singular))
    if rank != p:
        raise GateFailure("rank_deficient")
    if n - rank < protocol["minimum_residual_df"]:
        raise GateFailure("residual_df")
    condition = float(singular[0] / singular[-1])
    if not math.isfinite(condition) or condition > protocol["max_condition_number"]:
        raise GateFailure("condition_number")
    q, r, pivot = qr(scaled, mode="economic", pivoting=True)
    leverage = [math.fsum(float(value) ** 2 for value in row) for row in q]
    if max(leverage) >= protocol["max_leverage"]:
        raise GateFailure("leverage")
    permuted = solve_triangular(r, q.T @ y)
    coefficient = np.empty(p)
    coefficient[pivot] = permuted
    coefficient /= scales
    residual = y - x @ coefficient
    rmse = math.sqrt(math.fsum(float(value) ** 2 for value in residual) / n)
    if not np.isfinite(coefficient).all() or not math.isfinite(rmse):
        raise GateFailure("nonfinite_fit")
    return {
        "status": "estimable", "sample_count": n, "unique_age_count": len(set(ages)),
        "rank": rank, "residual_df": n - rank, "residual_rmse": rmse,
        "residual_rmse_denominator": "n", "condition_number": condition,
        "leverage_minimum": min(leverage), "leverage_maximum": max(leverage),
        "coefficients": [{"term": term, "estimate": float(value)} for term, value in zip(terms, coefficient)],
        "age_coefficient_per_12_months": float(coefficient[1]),
    }



def sign_family(values, zero):
    if values and min(values) > zero:
        return "positive"
    if values and max(values) < -zero:
        return "negative"
    return "mixed_or_numerically_zero"



class Comparison:
    def __init__(self, atol, rtol):
        self.atol, self.rtol, self.categories = atol, rtol, {}

    def check(self, expected, actual, category, path="root", allow_extra=False):
        stats = self.categories.setdefault(category, {"compared_leaves": 0, "maximum_absolute_numeric_difference": 0.0})
        if isinstance(expected, dict):
            require(isinstance(actual, dict), f"{path}: expected mapping")
            require(set(expected) <= set(actual) if allow_extra else set(expected) == set(actual), f"{path}: mapping keys")
            for key, value in expected.items():
                self.check(value, actual[key], category, f"{path}.{key}", allow_extra)
        elif isinstance(expected, list):
            require(isinstance(actual, list) and len(expected) == len(actual), f"{path}: list size")
            for index, (left, right) in enumerate(zip(expected, actual)):
                self.check(left, right, category, f"{path}[{index}]", allow_extra)
        else:
            stats["compared_leaves"] += 1
            if type(expected) is float:
                require(isinstance(actual, (int, float)) and math.isfinite(actual), f"{path}: finite numeric value")
                difference = abs(expected - actual)
                stats["maximum_absolute_numeric_difference"] = max(stats["maximum_absolute_numeric_difference"], difference)
                require(difference <= self.atol + self.rtol * abs(expected), f"{path}: independent numerical mismatch")
            else:
                require(expected == actual and type(expected) is type(actual), f"{path}: exact value mismatch")



def compare_csv(path, expected, comparison, category):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    require(len(rows) == len(expected), f"{path.name}: row count")
    for index, (wanted, row) in enumerate(zip(expected, rows)):
        parsed = {}
        for key, value in wanted.items():
            require(key in row, f"{path.name}: absent field {key}")
            token = row[key]
            if value is None:
                require(token == "", f"{path.name}: expected blank {key}")
                parsed[key] = None
            elif type(value) is int:
                parsed[key] = int(token)
            elif type(value) is float:
                parsed[key] = float(token)
            else:
                parsed[key] = token
        comparison.check(wanted, parsed, category, f"{path.name}[{index}]")



def numeric_deviations(independent, actual):
    """Separate numerical diagnostics so condition units do not mask slope error."""
    groups = {name: [] for name in ("coefficients", "age_coefficients", "residual_rmse", "leverage",
                                   "condition_number", "size_factors", "transformed_targets", "cohort_means",
                                   "model_summary_slopes")}
    for left, right in zip(independent["model_records"], actual["model_records"]):
        if left["status"] != "estimable":
            continue
        groups["coefficients"] += [abs(a["estimate"] - b["estimate"]) for a, b in zip(left["coefficients"], right["coefficients"])]
        groups["age_coefficients"].append(abs(left["age_coefficient_per_12_months"] - right["age_coefficient_per_12_months"]))
        for name in ("residual_rmse", "condition_number"):
            groups[name].append(abs(left[name] - right[name]))
        groups["leverage"] += [abs(left[key] - right[key]) for key in ("leverage_minimum", "leverage_maximum")]
    for left, right in zip(independent["sample_derived"], actual["sample_derived"]):
        if left["median_ratio_size_factor"] is None:
            continue
        groups["size_factors"].append(abs(left["median_ratio_size_factor"] - right["median_ratio_size_factor"]))
        for name in GENES:
            key = f"{name}_log2_normalized_plus_one"
            groups["transformed_targets"].append(abs(left[key] - right[key]))
    for left, right in zip(independent["cohort_summaries"], actual["cohort_summaries"]):
        groups["cohort_means"] += [abs(left[f"{name}_mean_log2_normalized_plus_one"] - right[f"{name}_mean_log2_normalized_plus_one"]) for name in GENES]
    for model, left in independent["model_specific_summaries"].items():
        right = actual["model_specific_summaries"][model]
        for key in ("full_cohort_age_coefficient_per_12_months", "deletion_age_coefficient_minimum", "deletion_age_coefficient_maximum"):
            if left[key] is not None:
                groups["model_summary_slopes"].append(abs(left[key] - right[key]))
    return {name: {"compared_values": len(values), "maximum_absolute_difference": max(values, default=0.0)}
            for name, values in groups.items()}



def input_failure_result(records, protocol, failure_code):
    """Construct all required unavailable slots without any normalization or fit."""
    fits = []
    for omitted in (None, *protocol["deletion_ages_months"]):
        set_id = "full" if omitted is None else f"omit_age_{omitted}"
        count = sum(row["age_months"] != omitted for row in records)
        for model in MODELS:
            fits.append({"fit_id": f"{set_id}.{model}", "set_id": set_id, "model": model,
                         "omitted_age_months": omitted, "sample_count": count,
                         "family": "full_cohort" if omitted is None else "leave_whole_age_cohort_out",
                         "status": "unavailable", "failure_code": failure_code,
                         "coefficients": [], "age_coefficient_per_12_months": None})
    summaries = {model: {"full_cohort_status": "unavailable", "full_cohort_age_coefficient_per_12_months": None,
                        "full_cohort_direction": "unavailable", "completed_deletion_fits": 0,
                        "required_deletion_fits": 6, "deletion_age_coefficient_minimum": None,
                        "deletion_age_coefficient_maximum": None, "sensitivity_family_status": "incomplete",
                        "complete_family_direction": "unavailable"} for model in MODELS}
    return {"model_records": fits, "normalization_sets": [], "sample_derived": [], "cohort_summaries": [],
            "classification": "descriptive_check_infeasible", "completed_model_fits": 0,
            "model_specific_summaries": summaries}


def frozen_documents(commit, protocol):
    require(re.fullmatch(r"[0-9a-f]{40}", commit or "") is not None, "Full public amendment SHA required")
    ancestor = protocol["parent"]
    documents = {}
    current = [BASE / "plan.md", BASE / "protocol.json", ROOT / ancestor["samples"]["path"],
               BASE / "review/pre_freeze_review.md", BASE / "review/pre_target_prefix_check.json"]
    inherited = [ROOT / ancestor[key]["path"] for key in ("plan", "protocol", "samples")]
    stopped = [ROOT / item["path"] for item in [ancestor["engine"], *ancestor["recorded_outputs"]]]
    for version, paths in ((commit, current), (ancestor["freeze_commit"], inherited), (ancestor["stop_commit"], stopped)):
        require(re.fullmatch(r"[0-9a-f]{40}", version) is not None, "Full ancestor SHA required")
        for path in paths:
            relative = path.relative_to(ROOT).as_posix()
            frozen = subprocess.check_output(["git", "show", f"{version}:{relative}"], cwd=ROOT)
            require(frozen == path.read_bytes(), f"Frozen document changed: {relative}")
            documents[f"{version}:{relative}"] = digest(path)
    for item in [ancestor[key] for key in ("engine", "plan", "protocol", "samples")] + ancestor["recorded_outputs"]:
        require(digest(ROOT / item["path"]) == {key: item[key] for key in ("bytes", "sha256")}, f"Ancestor declared digest: {item['path']}")
    inherited_protocol = json.loads((ROOT / ancestor["protocol"]["path"]).read_text())
    changed = {"analysis_id", "protocol_version", "measurement", "max_exact_integer", "date"}
    require(all(protocol.get(key) == value for key, value in inherited_protocol.items() if key not in changed), "Undeclared inherited scope change")
    require(protocol["max_count_estimate"] == inherited_protocol["max_exact_integer"], "Magnitude ceiling changed")
    require(protocol["conversion_relative_tolerance"] == "1e-12", "Conversion tolerance changed")
    require(protocol["count_availability_comparison"] == "exact_aggregated_decimal", "Exact availability required")
    return documents


class ConversionTracker:
    def __init__(self, tolerance):
        self.tolerance = Fraction(Decimal(tolerance))
        self.classes = {name: {"checked_values": 0, "positive_values": 0, "maximum": Fraction(0)} for name in CONVERSION_CLASSES}

    def convert(self, value, category):
        item = self.classes[category]
        try:
            converted, error = checked_binary64(value, self.tolerance)
        except NumericGate as failure:
            if failure.code == "float_conversion_error":
                item["checked_values"] += 1
                item["positive_values"] += int(value > 0)
            raise
        item["checked_values"] += 1
        item["positive_values"] += int(value > 0)
        item["maximum"] = max(item["maximum"], error)
        return converted

    def summary(self):
        result = {"relative_tolerance_exact": str(self.tolerance)}
        for name, item in self.classes.items():
            error = item["maximum"]
            result[name] = {"checked_values": item["checked_values"], "positive_values": item["positive_values"],
                            "maximum_relative_error": float(error),
                            "maximum_relative_error_exact": {"numerator": str(error.numerator), "denominator": str(error.denominator)}}
        return result


def aggregate_source(path, records, protocol):
    """Sum Fractions formed from exact decimal literals; no binary accumulation."""
    ids = [row["matrix_column"] for row in records]
    n, maximum = len(ids), protocol["max_count_estimate"]
    groups, multiplicity, totals = {}, Counter(), [Fraction(0)] * n
    source_rows = 0
    conversion = ConversionTracker(protocol["conversion_relative_tolerance"])
    try:
        with gzip.open(path, "rt", encoding="utf-8", newline="") as stream:
            header_line = stream.readline()
            header_bytes = header_line.encode("utf-8")
            expected = protocol["header"]
            if len(header_bytes) != expected["bytes"] or hashlib.sha256(header_bytes).hexdigest() != expected["sha256"]:
                raise GateFailure("matrix_header_hash")
            header = header_line.removesuffix("\n").removesuffix("\r").split("\t")
            if (len(header) != expected["library_columns"] + 1 or header[0] != "GeneName" or
                    len(set(header[1:])) != expected["library_columns"] or
                    any(re.fullmatch(r"[1-9][0-9]*", field) is None for field in header[1:])):
                raise GateFailure("matrix_header")
            if len(set(ids)) != n or any(header.count(column) != 1 for column in ids):
                raise GateFailure("matrix_samples")
            selected = [header.index(column) for column in ids]
            for source_line, line in enumerate(stream, 2):
                fields = line.removesuffix("\n").removesuffix("\r").split("\t")
                if len(fields) != len(header):
                    raise GateFailure("matrix_row_width")
                name = fields[0]
                if name in protocol["gene_name_missing_tokens"] or name.strip() != name:
                    raise GateFailure("gene_name")
                if name.startswith(tuple(protocol["excluded_prefixes"])):
                    raise GateFailure("unsupported_gene_row")
                row = []
                for library, column in zip(ids, selected):
                    try:
                        exact = parse_exact(fields[column], maximum)
                        conversion.convert(exact, "source_cells")
                        row.append(exact)
                    except NumericGate as failure:
                        raise GateFailure(failure.code, {"source_line": source_line, "matrix_column": library,
                                                       "gene_name": name, "numeric_token": fields[column]}) from failure
                prior = groups.get(name, [Fraction(0)] * n)
                aggregated = [left + right for left, right in zip(prior, row)]
                for value in aggregated:
                    magnitude_gate(value, maximum, "aggregate_overflow")
                totals = [left + right for left, right in zip(totals, row)]
                for value in totals:
                    magnitude_gate(value, maximum, "library_total_overflow")
                groups[name] = aggregated
                multiplicity[name] += 1
                source_rows += 1
        if not source_rows:
            raise GateFailure("empty_matrix")
        if min(totals) <= 0:
            raise GateFailure("zero_library")
        if any(name not in groups for name in GENES):
            raise GateFailure("missing_targets")
        float_groups = {}
        aggregated_totals = [Fraction(0)] * n
        for name, values in groups.items():
            converted = [conversion.convert(value, "symbol_aggregates") for value in values]
            require(all((a > 0) == (b > 0) for a, b in zip(values, converted)), "Exact reference membership changed on conversion")
            float_groups[name] = converted
            aggregated_totals = [left + right for left, right in zip(aggregated_totals, values)]
        require(aggregated_totals == totals, "Exact rational source/aggregate totals differ")
        for value in totals:
            magnitude_gate(value, maximum, "library_total_overflow")
            conversion.convert(value, "library_totals")
        audit = {
            "validation_complete": True, "source_gene_rows": source_rows,
            "retained_gene_count": len(groups), "unique_gene_name_count": len(groups),
            "duplicated_gene_name_count": sum(count > 1 for count in multiplicity.values()),
            "gene_group_multiplicities": dict(multiplicity),
            "target_source_row_multiplicities": {name: multiplicity[name] for name in GENES},
            "selected_library_columns_in_order": ids,
            "source_library_totals_exact_in_sample_order": [canonical_decimal_text(value) for value in totals],
            "aggregated_library_totals_exact_in_sample_order": [canonical_decimal_text(value) for value in aggregated_totals],
            "aggregation_preserves_library_totals_exactly": True,
            "binary64_reference_positivity_matches_exact": True,
            "gene_aggregation": protocol["gene_aggregation"], "exact_aggregation": protocol["exact_aggregation"],
            "binary64_conversion": conversion.summary(),
            "header": {"bytes": len(header_bytes), "sha256": hashlib.sha256(header_bytes).hexdigest()},
            "upstream_feature_export_identity_verified": False,
        }
        return groups, float_groups, totals, audit
    except (GateFailure, NumericGate) as failure:
        if not isinstance(failure, GateFailure):
            failure = GateFailure(failure.code)
        failure.audit = {"validation_complete": False, "validated_source_rows": source_rows,
                         "binary64_conversion": conversion.summary()}
        raise failure


def independent_normalization(groups, float_groups, subset, protocol):
    n = len(subset)
    required = math.ceil(n * protocol["minimum_gene_count_sample_fraction"])
    depth = {}
    for name in GENES:
        passing = sum(groups[name][i] >= protocol["minimum_gene_count"] for i in subset)
        depth[name] = {"minimum_count_estimate_exact": str(protocol["minimum_gene_count"]),
                       "required_samples": required, "passing_samples": passing,
                       "passes": passing >= required, "comparison": "exact_aggregated_decimal"}
    if not all(value["passes"] for value in depth.values()):
        raise GateFailure("target_availability", depth)
    reference_names = [name for name, values in groups.items() if all(values[i] > 0 for i in subset)]
    references = len(reference_names)
    if references < protocol["minimum_reference_genes"]:
        raise GateFailure("reference_genes")
    try:
        ratios = [[] for _ in subset]
        for name in reference_names:
            logs = [math.log(float_groups[name][i]) for i in subset]
            mean_log = math.fsum(logs) / n
            for column, log_value in enumerate(logs):
                ratios[column].append(math.exp(log_value - mean_log))
        factors = [statistics.median(column) for column in ratios]
        if any(not math.isfinite(value) or value <= 0 for value in factors):
            raise GateFailure("size_factors")
        rescale = math.exp(math.fsum(math.log(value) for value in factors) / n)
        factors = [value / rescale for value in factors]
        if any(not math.isfinite(value) or value <= 0 for value in factors):
            raise GateFailure("size_factors")
        transformed = {name: [math.log2(1 + float_groups[name][i] / factor) for i, factor in zip(subset, factors)] for name in GENES}
    except (ValueError, OverflowError, ZeroDivisionError) as failure:
        raise GateFailure("normalization_nonfinite") from failure
    for values in transformed.values():
        if any(not math.isfinite(value) for value in values):
            raise GateFailure("nonfinite_target")
        if max(values) == min(values):
            raise GateFailure("constant_target")
    return factors, transformed, references, depth


def reconstruct(groups, float_groups, totals, records, protocol):
    fits, normalized, derived, summaries = [], [], [], []
    full_failed = False
    for omitted in (None, *protocol["deletion_ages_months"]):
        set_id = "full" if omitted is None else f"omit_age_{omitted}"
        subset = [i for i, row in enumerate(records) if row["age_months"] != omitted]
        base = {"set_id": set_id, "omitted_age_months": omitted, "sample_count": len(subset)}
        failed, factors, transformed = None, None, None
        if full_failed:
            failed = GateFailure("full_cohort_gate_failed")
        else:
            try:
                factors, transformed, references, depth = independent_normalization(groups, float_groups, subset, protocol)
                normalized.append(base | {"status": "available", "all_positive_reference_genes": references,
                                          "target_count_depth": depth, "count_availability_comparison": "exact_aggregated_decimal"})
            except GateFailure as failure:
                failed = failure
        if failed:
            record = base | {"status": "unavailable", "failure_code": failed.code}
            if failed.detail is not None:
                record["target_count_depth"] = failed.detail
            normalized.append(record)
        if not full_failed:
            for position, original in enumerate(subset):
                row = dict(records[original])
                row.update({"set_id": set_id, "omitted_age_months": omitted,
                            AGE_TERM: (row["age_months"] - protocol["age_center_months"]) / protocol["age_scale_months"],
                            "library_total_count_estimate_exact": canonical_decimal_text(totals[original]),
                            "median_ratio_size_factor": factors[position] if factors else None})
                for name in GENES:
                    row[f"{name}_count_estimate_exact"] = canonical_decimal_text(groups[name][original])
                    row[f"{name}_log2_normalized_plus_one"] = transformed[name][position] if transformed else None
                derived.append(row)
        ages = [records[i]["age_months"] for i in subset]
        age_term = [(age - protocol["age_center_months"]) / protocol["age_scale_months"] for age in ages]
        for model in MODELS:
            fit = base | {"fit_id": f"{set_id}.{model}", "model": model,
                          "family": "full_cohort" if omitted is None else "leave_whole_age_cohort_out"}
            failure = failed
            if failure is None:
                columns, terms = [np.ones(len(subset)), age_term], ["intercept", AGE_TERM]
                if model == MODELS[1]:
                    columns += [transformed["Adgre1"], transformed["Csf1r"]]
                    terms += ["log2_Adgre1", "log2_Csf1r"]
                try:
                    fit.update(independent_fit(transformed["Cd38"], np.column_stack(columns), terms, ages, protocol))
                except GateFailure as caught:
                    failure = caught
            if failure:
                fit.update({"status": "unavailable", "failure_code": failure.code,
                            "coefficients": [], "age_coefficient_per_12_months": None})
            fits.append(fit)
        if omitted is None:
            full_failed = any(fit["status"] != "estimable" for fit in fits)
            if transformed:
                for age in protocol["deletion_ages_months"]:
                    positions = [i for i, value in enumerate(ages) if value == age]
                    summary = {"age_months": age, "sample_count": len(positions)}
                    for name in GENES:
                        summary[f"{name}_mean_log2_normalized_plus_one"] = math.fsum(transformed[name][i] for i in positions) / len(positions)
                    summaries.append(summary)
    if any(fit["status"] != "estimable" for fit in fits[:2]):
        label = "descriptive_check_infeasible"
    elif any(fit["status"] != "estimable" for fit in fits):
        label = "descriptive_sensitivity_family_incomplete"
    else:
        direction = sign_family([fit["age_coefficient_per_12_months"] for fit in fits], protocol["numerical_zero"])
        label = (f"uniformly_{direction}_descriptive_direction" if direction in ("positive", "negative")
                 else "mixed_or_numerically_zero_descriptive_direction")
    per_model = {}
    for model in MODELS:
        family = [fit for fit in fits if fit["model"] == model]
        valid = [fit["age_coefficient_per_12_months"] for fit in family[1:] if fit["status"] == "estimable"]
        full = family[0]["age_coefficient_per_12_months"]
        complete = all(fit["status"] == "estimable" for fit in family)
        per_model[model] = {
            "full_cohort_status": family[0]["status"], "full_cohort_age_coefficient_per_12_months": full,
            "full_cohort_direction": sign_family([full], protocol["numerical_zero"]) if full is not None else "unavailable",
            "completed_deletion_fits": len(valid), "required_deletion_fits": 6,
            "deletion_age_coefficient_minimum": min(valid) if valid else None,
            "deletion_age_coefficient_maximum": max(valid) if valid else None,
            "sensitivity_family_status": "complete" if complete else "incomplete",
            "complete_family_direction": sign_family([full, *valid], protocol["numerical_zero"]) if complete else "unavailable",
        }
    return {"model_records": fits, "normalization_sets": normalized, "sample_derived": derived,
            "cohort_summaries": summaries, "classification": label,
            "completed_model_fits": sum(fit["status"] == "estimable" for fit in fits),
            "model_specific_summaries": per_model}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-commit", required=True)
    parser.add_argument("--matrix", type=Path, default=ROOT / "data/raw/GSE314817/GSE314817_mouse_raw_counts_wo_muscle.txt.gz")
    parser.add_argument("--output-dir", type=Path, default=BASE)
    parser.add_argument("--report", type=Path, default=BASE / "review/numerical-review.json")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args(argv)
    protocol = json.loads((BASE / "protocol.json").read_text())
    documents = frozen_documents(args.freeze_commit, protocol)
    runtime = {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__}
    require(runtime == protocol["runtime"], "Frozen runtime differs")
    # Require a completed primary execution and frozen source identity before parsing.
    execution = json.loads((args.output_dir / "execution.json").read_text())
    source = json.loads((args.output_dir / "counts-source.json").read_text())
    provenance = execution["provenance"]
    require(provenance["public_freeze_commit"] == args.freeze_commit, "Primary amendment freeze")
    require(provenance["parent"] == protocol["parent"], "Primary parent provenance")
    require(set(execution["output_hashes"]) == set(OUTPUTS) - {"execution.json"}, "Primary output inventory")
    for name, recorded in execution["output_hashes"].items():
        require(digest(args.output_dir / name) == recorded, f"Primary output hash: {name}")
    require(digest(ROOT / provenance["engine"]["filename"]) == {key: provenance["engine"][key] for key in ("bytes", "sha256")}, "Primary code identity")
    for relative, recorded in provenance["project_dependencies"].items():
        require(digest(ROOT / relative) == recorded, f"Primary dependency identity: {relative}")
    samples_path = ROOT / protocol["parent"]["samples"]["path"]
    for key, path in (("protocol", BASE / "protocol.json"), ("plan", BASE / "plan.md"), ("sample_map", samples_path)):
        require(digest(path) == provenance[key], f"Primary {key} identity")
    command = execution["command"]
    require(command[:2] == ["python3", "tools/gse314817_fractional_descriptive.py"], "Primary command executable")
    require(command.count("--freeze-commit") == 1 and command[command.index("--freeze-commit") + 1] == args.freeze_commit, "Primary command freeze")
    require("--verify" not in command, "Primary execution must precede replay")
    identity = digest(args.matrix)
    require(identity == {"bytes": protocol["expected_matrix_bytes"], "sha256": protocol["expected_matrix_sha256"]}, "Compressed source identity")
    require(source["identity"] == identity | {"filename": protocol["matrix_filename"], "url": protocol["matrix_url"]}, "Primary source identity")
    require(source["status"] == "available", "Primary source availability")
    records = samples_from_csv(samples_path, protocol)
    actual = json.loads((args.output_dir / "results.json").read_text())
    input_stop = None
    try:
        groups, float_groups, totals, audit = aggregate_source(args.matrix, records, protocol)
        independently = reconstruct(groups, float_groups, totals, records, protocol)
    except GateFailure as failure:
        require(failure.code == actual.get("failure_code"), "Independent input failure differs from primary")
        audit = failure.audit
        input_stop = {"failure_code": failure.code, "detail": failure.detail}
        independently = input_failure_result(records, protocol, failure.code)
    comparison = Comparison(**protocol["verification"])
    for key in ("strict_cohort_screen_passed", "age_collection_day_separable", "inferential_intervals_or_p_values",
                "confirmatory_evidence", "upstream_feature_export_identity_verified", "upstream_assignment_parameters_verified",
                "is_new_cohort_relative_to_parent"):
        comparison.check(False, actual[key], "evidence_limits", key)
    for key in ("measurement", "evidence_role", "gene_aggregation", "analysis_id", "dataset", "numeric_input_policy", "exact_aggregation"):
        comparison.check(protocol[key], actual[key], "identity", key)
    comparison.check(audit, actual["source_schema"], "exact_accounting_and_conversion", allow_extra=True)
    for key, expected in independently.items():
        comparison.check(expected, actual[key], key, allow_extra=True)
    compare_csv(args.output_dir / "sample-derived.csv", independently["sample_derived"], comparison, "derived_csv")
    compare_csv(args.output_dir / "cohort-summaries.csv", independently["cohort_summaries"], comparison, "summary_csv")
    model_rows = []
    for fit in independently["model_records"]:
        common = {key: value for key, value in fit.items() if key != "coefficients"}
        model_rows.extend([common | coefficient for coefficient in fit["coefficients"]] if fit["status"] == "estimable" else [common])
    compare_csv(args.output_dir / "model-results.csv", model_rows, comparison, "model_csv")
    comparison.check(independently["classification"], execution["classification"], "execution_summary")
    comparison.check(independently["completed_model_fits"], execution["completed_model_fits"], "execution_summary")
    require(actual["provenance"] == provenance and actual["counts_source"] == source, "Primary repeated provenance")
    forbidden = {"standard_error", "p_value", "interval_lower", "interval_upper", "confidence_interval"}
    for fit in actual["model_records"]:
        require(not forbidden.intersection(fit), "Unexpected inferential output")
        for coefficient in fit["coefficients"]:
            require(not forbidden.intersection(coefficient), "Unexpected coefficient inference")
    report = {
        "schema_version": 1, "status": "pass", "analysis_id": protocol["analysis_id"],
        "review_type": "separate_AI_computational_implementation_not_human_review_or_biological_replication",
        "public_freeze_commit": args.freeze_commit, "source": source["identity"],
        "frozen_documents": documents,
        "checker": {"filename": Path(__file__).relative_to(ROOT).as_posix(), **digest(__file__)},
        "checker_dependencies": {"exact_fraction.py": digest(Path(__file__).with_name("exact_fraction.py"))},
        "primary_engine": provenance["engine"], "primary_dependencies": provenance["project_dependencies"],
        "parent": protocol["parent"], "runtime": runtime, "tolerances": protocol["verification"],
        "primary_output_hashes": {name: digest(args.output_dir / name) for name in OUTPUTS},
        "comparison": comparison.categories, "numeric_deviations": numeric_deviations(independently, actual),
        "aggregation": {key: audit[key] for key in ("validation_complete", "validated_source_rows", "source_gene_rows", "unique_gene_name_count",
                        "duplicated_gene_name_count", "target_source_row_multiplicities", "source_library_totals_exact_in_sample_order") if key in audit},
        "multiplicities_sha256": (hashlib.sha256(json_bytes(audit["gene_group_multiplicities"])).hexdigest()
                                  if "gene_group_multiplicities" in audit else None),
        "binary64_conversion": audit["binary64_conversion"], "input_stop_evidence": input_stop,
        "normalization_sets": independently["normalization_sets"], "model_records": independently["model_records"],
        "classification": independently["classification"], "model_specific_summaries": independently["model_specific_summaries"],
        "completed_model_fits": independently["completed_model_fits"],
        "strict_cohort_screen_passed": False, "confirmatory_evidence": False,
        "upstream_assignment_parameters_verified": False, "inferential_intervals_or_p_values": False,
        "methods": ["Exact Fraction sums of Decimal-parsed literals; no Decimal-context arithmetic or binary accumulation",
                    "Exact relative binary64 conversion errors for source cells, symbol sums and library totals",
                    "Exact target-availability and reference-positivity decisions before floating normalization",
                    "Scalar math.log/math.fsum geometric means and statistics.median of ratios separately for each subset",
                    "Pivoted SciPy QR coefficients; separate singular-value rank and condition diagnostics",
                    "Exact metadata/totals/multiplicities and numerical JSON/CSV comparisons"],
    }
    if args.verify:
        recorded = json.loads(args.report.read_text())
        Comparison(**protocol["verification"]).check(report, recorded, "review_replay")
        print("Independent fractional-count audit replay passed offline without writes")
    else:
        require(args.report.resolve().is_relative_to((BASE / "review").resolve()), "Review output must remain in review/")
        with args.report.open("xb") as handle:
            handle.write(json_bytes(report))
        print(f"Independent fractional-count audit passed: {report['classification']}; {report['completed_model_fits']} point fits")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, GateFailure, NumericGate, OSError, ValueError, KeyError) as failure:
        print(f"Independent fractional-count audit stopped: {failure}", file=sys.stderr)
        raise SystemExit(1)



