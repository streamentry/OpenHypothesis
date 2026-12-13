#!/usr/bin/env python3
"""Run the separately frozen GSE314817 fractional-count amendment.

Exact decimal coefficient/exponent arithmetic precedes checked binary64
normalization and the unchanged 14 descriptive OLS slots. The v1 engine and
its six recorded artifacts are immutable dependencies. Plain --verify is
offline; explicit --verify --download may restore only the checksum-pinned
source cache. Neither verification mode changes recorded outputs.
"""

import sys

sys.dont_write_bytecode = True

import argparse
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import gzip
import hashlib
import json
import math
from pathlib import Path
import platform
import re
import subprocess

import numpy as np

import gse314817_descriptive as parent
from bulk_analysis import AnalysisError, compare_results, file_digest, json_text, table_csv, verify_artifacts


ROOT = parent.ROOT
ANALYSIS_DIR = ROOT / "research/analyses/OH-0002/gse314817-fractional-descriptive"
PARENT_DIR = parent.ANALYSIS_DIR
ANALYSIS_ID = "OH-0002-GSE314817-fractional-descriptive-v1.1"
MEASUREMENT = "symbol_aggregated_supplied_count_estimates"
PARENT_FREEZE = "9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2"
PARENT_ENGINE_SHA256 = "8ebfc0cda1c08994fc61cb52a58b8a9735983e6ca314054bedb2a729d0c0b8f0"
SOURCE_SHA256 = "8ce8d807e0bf76afc740a5459e2f473c33ca49bc5e7ea5c2bae6cf3658e0c338"
GENES, MODELS = parent.GENES, parent.MODELS
ZERO = (0, 0)
CONVERSION_CLASSES = ("source_cells", "symbol_aggregates", "library_totals")


def validate_protocol(protocol, inherited=None):
    """Only the explicitly declared numeric-domain amendment may differ."""
    if inherited is None:
        inherited = json.loads((PARENT_DIR / "protocol.json").read_text())
    parent.validate_protocol(inherited)
    changed = {"analysis_id", "protocol_version", "measurement", "max_exact_integer", "date"}
    for key, expected in inherited.items():
        if key not in changed and (key not in protocol or protocol[key] != expected):
            raise AnalysisError("protocol", f"Inherited setting changed or missing: {key}")
    required = {
        "analysis_id": ANALYSIS_ID, "protocol_version": "1.1", "measurement": MEASUREMENT,
        "numeric_input_policy": "finite_nonnegative_decimal_count_estimates",
        "exact_aggregation": "decimal_coefficient_sums_before_binary64",
        "expected_matrix_sha256": SOURCE_SHA256,
        "max_count_estimate": 9007199254740991,
        "positive_float_underflow_policy": "stop",
        "conversion_relative_tolerance": "1e-12",
        "count_availability_comparison": "exact_aggregated_decimal",
        "minimum_gene_count_unit": "supplied_count_estimate_units",
        "reference_positivity_comparison": "exact_aggregated_decimal_preserved_by_conversion",
        "conversion_error_report_groups": list(CONVERSION_CLASSES),
        "upstream_assignment_parameters_verified": False, "pre_target_amendment": True,
        "prior_access": {"validated_complete_source_rows": 5, "first_rejected_source_line": 7,
                         "gene_name": "Tcea1", "library": "1405838", "literal": "6530.978",
                         "target_outcomes_known": False, "later_rows_inspected": False},
    }
    for key, expected in required.items():
        if protocol.get(key) != expected:
            raise AnalysisError("protocol", f"Unsupported or missing amended setting: {key}")
    if "max_exact_integer" in protocol:
        raise AnalysisError("protocol", "Fractional estimates have a magnitude ceiling, not an integer domain")
    ancestry = protocol.get("parent", {})
    if ancestry.get("freeze_commit") != PARENT_FREEZE or re.fullmatch(r"[0-9a-f]{40}", ancestry.get("stop_commit", "")) is None:
        raise AnalysisError("parent_protocol", "The original freeze and a full public stop commit are required")
    engine = ancestry.get("engine", {})
    if engine != {"path": "tools/gse314817_descriptive.py", "bytes": 44247, "sha256": PARENT_ENGINE_SHA256}:
        raise AnalysisError("parent_engine", "The immutable v1 engine identity differs")
    for key, filename in (("plan", "plan.md"), ("protocol", "protocol.json"), ("samples", "samples.csv")):
        expected = {"path": f"research/analyses/OH-0002/gse314817-descriptive/{filename}", **file_digest(PARENT_DIR / filename)}
        if ancestry.get(key) != expected:
            raise AnalysisError("parent_document", f"Parent {key} identity differs")
    outputs = ancestry.get("recorded_outputs")
    expected_paths = {f"research/analyses/OH-0002/gse314817-descriptive/{name}" for name in parent.OUTPUT_NAMES}
    if (not isinstance(outputs, list) or len(outputs) != 6
            or any(not isinstance(item, dict) or set(item) != {"path", "bytes", "sha256"} for item in outputs)
            or {item["path"] for item in outputs} != expected_paths
            or any(type(item["bytes"]) is not int or item["bytes"] <= 0
                   or re.fullmatch(r"[0-9a-f]{64}", item.get("sha256", "")) is None for item in outputs)):
        raise AnalysisError("parent_outputs", "Pin the complete six-file original output inventory")


def check_freezes(commit, protocol_path, plan_path, samples_path, protocol):
    parent.check_freeze(commit, protocol_path, plan_path, samples_path)
    parent.check_freeze(protocol["parent"]["freeze_commit"], PARENT_DIR / "protocol.json", PARENT_DIR / "plan.md", PARENT_DIR / "samples.csv")
    documents = [protocol["parent"][key] for key in ("engine", "plan", "protocol", "samples")]
    for item in [*documents, *protocol["parent"]["recorded_outputs"]]:
        path = ROOT / item["path"]
        if file_digest(path) != {key: item[key] for key in ("bytes", "sha256")}:
            raise AnalysisError("parent_changed", f"Immutable parent identity changed: {item['path']}")
        try:
            frozen = subprocess.check_output(
                ["git", "show", f"{protocol['parent']['stop_commit']}:{item['path']}"], cwd=ROOT, stderr=subprocess.PIPE
            )
        except subprocess.CalledProcessError as error:
            raise AnalysisError("parent_stop_commit", f"Cannot recover parent stop artifact: {item['path']}") from error
        if frozen != path.read_bytes():
            raise AnalysisError("parent_stop_commit", f"Parent artifact differs from public stop commit: {item['path']}")


def parts_from_decimal(value):
    """Canonical nonnegative coefficient/exponent; no context-rounded arithmetic."""
    if not value:
        return ZERO
    _, digits, exponent = value.as_tuple()
    digits = list(digits)
    while digits[-1] == 0:
        digits.pop()
        exponent += 1
    return int(Decimal((0, tuple(digits), 0))), exponent


def decimal_from_parts(value):
    coefficient, exponent = value
    return Decimal((0, Decimal(coefficient).as_tuple().digits, exponent))


def exact_text(value):
    return str(decimal_from_parts(value))


def add_exact(left, right):
    if not left[0]:
        return right
    if not right[0]:
        return left
    exponent = min(left[1], right[1])
    coefficient = left[0] * 10 ** (left[1] - exponent) + right[0] * 10 ** (right[1] - exponent)
    while coefficient % 10 == 0:
        coefficient //= 10
        exponent += 1
    return coefficient, exponent


def greater_than_integer(value, threshold):
    coefficient, exponent = value
    return coefficient * 10**exponent > threshold if exponent >= 0 else coefficient > threshold * 10**(-exponent)


def at_least_integer(value, threshold):
    coefficient, exponent = value
    return coefficient * 10**exponent >= threshold if exponent >= 0 else coefficient >= threshold * 10**(-exponent)


def conversion_audit(tolerance):
    bound = Fraction(Decimal(tolerance))
    return {"tolerance": bound, "classes": {name: {"checked_values": 0, "positive_values": 0, "maximum": (0, 1)} for name in CONVERSION_CLASSES}}


def checked_float(value, category, audit, location):
    """Compare exact binary64 and decimal rationals with integer cross-products."""
    converted = float(decimal_from_parts(value))
    report = audit["classes"][category]
    report["checked_values"] += 1
    report["positive_values"] += int(value[0] > 0)
    if not math.isfinite(converted) or (value[0] == 0 and converted != 0):
        report["failed_conversion"] = {"location": location, "reason": "nonfinite_or_zero_not_preserved"}
        raise AnalysisError("float_conversion", f"Nonfinite or zero-changing binary64 conversion at {location}")
    if not value[0]:
        return converted
    coefficient, exponent = value
    numerator, denominator = (coefficient * 10**exponent, 1) if exponent >= 0 else (coefficient, 10**(-exponent))
    float_numerator, float_denominator = converted.as_integer_ratio()
    error_numerator = abs(float_numerator * denominator - numerator * float_denominator)
    error_denominator = numerator * float_denominator
    maximum_numerator, maximum_denominator = report["maximum"]
    if error_numerator * maximum_denominator > maximum_numerator * error_denominator:
        report["maximum"] = error_numerator, error_denominator
    if converted <= 0:
        report["failed_conversion"] = {"location": location, "reason": "positive_underflow"}
        raise AnalysisError("float_conversion", f"Positivity-losing binary64 conversion at {location}")
    tolerance = audit["tolerance"]
    if error_numerator * tolerance.denominator > error_denominator * tolerance.numerator:
        report["failed_conversion"] = {"location": location, "reason": "relative_error_exceeds_tolerance"}
        raise AnalysisError("float_conversion_error", f"Exact relative binary64 conversion error exceeds the frozen tolerance at {location}")
    return converted


def conversion_summary(audit):
    result = {"relative_tolerance_exact": str(audit["tolerance"]), "comparison": "exact integer cross-products of rational representations"}
    for category, item in audit["classes"].items():
        maximum = Fraction(*item["maximum"])
        result[category] = {"checked_values": item["checked_values"], "positive_values": item["positive_values"],
                            "maximum_relative_error": float(maximum),
                            "maximum_relative_error_exact": {"numerator": str(Decimal(maximum.numerator)), "denominator": str(Decimal(maximum.denominator))}}
        if "failed_conversion" in item:
            result[category]["failed_conversion"] = item["failed_conversion"]
    return result


def parse_estimate(text, line, column, protocol, audit):
    try:
        value = Decimal(text)
    except (InvalidOperation, ValueError) as error:
        raise AnalysisError("invalid_count_estimate", f"Invalid decimal at source line {line}, library {column}") from error
    if (not value.is_finite() or parent.NUMBER_PATTERN.fullmatch(text) is None
            or value < 0 or value > protocol["max_count_estimate"]):
        raise AnalysisError("invalid_count_estimate", f"Count estimate is not a finite nonnegative in-range decimal at source line {line}, library {column}")
    exact = parts_from_decimal(value)
    checked_float(exact, "source_cells", audit, f"source line {line}, library {column}")
    return exact


def read_matrix(path, records, protocol):
    n = len(records)
    groups, multiplicities = {}, Counter()
    totals, source_rows = [ZERO] * n, 0
    maximum = protocol["max_count_estimate"]
    conversion = conversion_audit(protocol["conversion_relative_tolerance"])
    audit = {"validation_complete": False, "validated_source_rows": 0}
    try:
        with gzip.open(path, "rb") as handle:
            raw_header = handle.readline()
            expected = protocol["header"]
            if len(raw_header) != expected["bytes"] or hashlib.sha256(raw_header).hexdigest() != expected["sha256"]:
                raise AnalysisError("matrix_header_hash", "Header differs from the pre-outcome byte snapshot")
            header = raw_header.decode("utf-8").removesuffix("\n").removesuffix("\r").split("\t")
            if (len(header) != expected["library_columns"] + 1 or header[0] != "GeneName"
                    or any(re.fullmatch(r"[1-9][0-9]*", item) is None for item in header[1:])
                    or len(set(header[1:])) != expected["library_columns"]):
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
                row = [parse_estimate(fields[index], line_number, column, protocol, conversion) for index, column in zip(selected, columns)]
                aggregate = groups.setdefault(symbol, [ZERO] * n)
                for index, value in enumerate(row):
                    aggregate[index] = add_exact(aggregate[index], value)
                    if greater_than_integer(aggregate[index], maximum):
                        raise AnalysisError("aggregate_overflow", f"Exact GeneName aggregate exceeds the magnitude bound: {symbol}")
                    totals[index] = add_exact(totals[index], value)
                    if greater_than_integer(totals[index], maximum):
                        raise AnalysisError("library_total_overflow", f"Selected library total exceeds the magnitude bound: {columns[index]}")
                multiplicities[symbol] += 1
                source_rows += 1
                audit["validated_source_rows"] = source_rows
        if source_rows == 0:
            raise AnalysisError("empty_matrix", "Source contains no gene rows")
        if any(not value[0] for value in totals):
            raise AnalysisError("zero_library", "A selected library has zero total count estimates")
        missing = [gene for gene in GENES if gene not in groups]
        if missing:
            raise AnalysisError("missing_targets", "Missing exact target GeneName values: " + ", ".join(missing))
        aggregated_totals = [ZERO] * n
        counts = np.empty((len(groups), n), dtype=np.float64)
        indices = {}
        for index, (symbol, values) in enumerate(groups.items()):
            if symbol in GENES:
                indices[symbol] = index
            for position, value in enumerate(values):
                counts[index, position] = checked_float(value, "symbol_aggregates", conversion, f"aggregate {symbol}, library {columns[position]}")
                if bool(value[0]) != bool(counts[index, position] > 0):
                    raise AnalysisError("reference_positivity", "Binary64 positivity differs from exact aggregate positivity")
                aggregated_totals[position] = add_exact(aggregated_totals[position], value)
        if aggregated_totals != totals:
            raise AnalysisError("aggregation_totals", "Exact aggregation did not preserve library totals")
        for column, total in zip(columns, totals):
            checked_float(total, "library_totals", conversion, f"library total {column}")
        exact = {"targets": {gene: groups[gene] for gene in GENES}, "library_totals": totals}
        audit = {
            "validation_complete": True, "source_gene_rows": source_rows,
            "retained_gene_count": len(groups), "unique_gene_name_count": len(groups),
            "duplicated_gene_name_count": sum(value > 1 for value in multiplicities.values()),
            "gene_group_multiplicities": dict(multiplicities),
            "target_source_row_multiplicities": {gene: multiplicities[gene] for gene in GENES},
            "selected_library_columns_in_order": columns,
            "source_library_totals_exact_in_sample_order": [exact_text(value) for value in totals],
            "aggregated_library_totals_exact_in_sample_order": [exact_text(value) for value in aggregated_totals],
            "aggregation_preserves_library_totals_exactly": True,
            "binary64_reference_positivity_matches_exact": True,
            "gene_aggregation": protocol["gene_aggregation"], "exact_aggregation": protocol["exact_aggregation"],
            "binary64_conversion": conversion_summary(conversion),
            "header": {"bytes": len(raw_header), "sha256": hashlib.sha256(raw_header).hexdigest()},
            "count_validation_scope": "Every source row in all 51 metadata-selected libraries; other libraries are not analysis inputs.",
            "upstream_feature_export_identity_verified": False,
        }
        return counts, indices, exact, audit
    except (AnalysisError, OSError, EOFError, UnicodeError, ValueError, OverflowError) as error:
        if not isinstance(error, AnalysisError):
            error = AnalysisError("matrix_read", f"Could not parse the complete compressed matrix: {error}")
        audit["binary64_conversion"] = conversion_summary(conversion)
        error.matrix_audit = audit
        raise error


def normalize_set(counts, gene_indices, exact_targets, protocol):
    required = math.ceil(counts.shape[1] * protocol["minimum_gene_count_sample_fraction"])
    depth = {}
    for gene in GENES:
        passing = sum(at_least_integer(value, protocol["minimum_gene_count"]) for value in exact_targets[gene])
        depth[gene] = {"minimum_count_estimate_exact": str(protocol["minimum_gene_count"]),
                       "required_samples": required, "passing_samples": passing, "passes": passing >= required,
                       "comparison": "exact_aggregated_decimal"}
    if not all(item["passes"] for item in depth.values()):
        error = AnalysisError("target_availability", "A fixed target fails the exact aggregated count-estimate >=10 rule")
        error.count_depth = depth
        raise error
    # Exact >=10 values cannot round below 10; the inherited floating check
    # cannot newly reject a set that passes this stricter exact comparison.
    transformed, factors, report = parent.normalize_set(counts, gene_indices, protocol)
    report["target_count_depth"] = depth
    report["count_availability_comparison"] = "exact_aggregated_decimal"
    return transformed, factors, report


def amend_identity(result, protocol):
    result.update({"analysis_id": ANALYSIS_ID, "protocol_version": "1.1", "measurement": MEASUREMENT,
                   "numeric_input_policy": protocol["numeric_input_policy"], "exact_aggregation": protocol["exact_aggregation"],
                   "count_availability_comparison": "exact_aggregated_decimal",
                   "minimum_gene_count_unit": "supplied_count_estimate_units",
                   "upstream_assignment_parameters_verified": False,
                   "is_new_cohort_relative_to_parent": False,
                   "amendment_access_disclosure": "Five complete source rows and one non-target fractional token were known; no target outcomes informed this amendment"})
    return result


def failure_result(error, records, protocol):
    return amend_identity(parent.failure_result(error, records, protocol), protocol)


def run_analysis(counts, records, gene_indices, exact, protocol):
    result = amend_identity(parent.base_result(protocol, records), protocol)
    counts = np.asarray(counts, dtype=float)
    if (counts.ndim != 2 or counts.shape[1] != len(records) or np.any(~np.isfinite(counts)) or np.any(counts < 0)
            or np.any(counts > protocol["max_count_estimate"])
            or set(gene_indices) != set(GENES) or set(exact.get("targets", {})) != set(GENES)
            or len(set(gene_indices.values())) != 3
            or any(type(index) is not int or not 0 <= index < counts.shape[0] for index in gene_indices.values())
            or len(exact.get("library_totals", [])) != len(records)
            or any(len(exact["targets"][gene]) != len(records) for gene in GENES)):
        return failure_result(AnalysisError("analysis_input", "Invalid count-estimate matrix or exact target accounting"), records, protocol)
    if any(not value[0] or greater_than_integer(value, protocol["max_count_estimate"]) for value in exact["library_totals"]):
        return failure_result(AnalysisError("library_total", "Nonpositive or out-of-bound exact library total"), records, protocol)
    if any(counts[gene_indices[gene], index] != float(decimal_from_parts(value))
           for gene in GENES for index, value in enumerate(exact["targets"][gene])):
        return failure_result(AnalysisError("exact_target_alignment", "Exact target values differ from the numerical matrix"), records, protocol)
    full_failed = False
    for set_id, omitted, subset in parent.fit_specifications(records, protocol):
        metadata = {"set_id": set_id, "omitted_age_months": omitted, "sample_count": len(subset)}
        if full_failed:
            reason = "Full-cohort gate failed; no replacement analysis is attempted"
            result["normalization_sets"].append(metadata | {"status": "unavailable", "failure_code": "full_cohort_gate_failed", "failure_reason": reason})
            result["model_records"].extend(parent.unavailable_fit(set_id, omitted, model, len(subset), "full_cohort_gate_failed", reason) for model in MODELS)
            continue
        transformed, factors = None, None
        try:
            exact_subset = {gene: [exact["targets"][gene][i] for i in subset] for gene in GENES}
            transformed, factors, normalization = normalize_set(counts[:, subset], gene_indices, exact_subset, protocol)
            result["normalization_sets"].append(metadata | normalization)
        except AnalysisError as error:
            failure = metadata | {"status": "unavailable", "failure_code": error.code, "failure_reason": str(error)}
            if hasattr(error, "count_depth"):
                failure["target_count_depth"] = error.count_depth
            result["normalization_sets"].append(failure)
            result["model_records"].extend(parent.unavailable_fit(set_id, omitted, model, len(subset), error.code, str(error)) for model in MODELS)
        for position, original in enumerate(subset):
            record = dict(records[original])
            record.update({"set_id": set_id, "omitted_age_months": omitted,
                           parent.AGE_TERM: (record["age_months"] - protocol["age_center_months"]) / protocol["age_scale_months"],
                           "library_total_count_estimate_exact": exact_text(exact["library_totals"][original]),
                           "median_ratio_size_factor": float(factors[position]) if factors is not None else None})
            for gene in GENES:
                record[f"{gene}_count_estimate_exact"] = exact_text(exact["targets"][gene][original])
                record[f"{gene}_log2_normalized_plus_one"] = float(transformed[gene][position]) if transformed is not None else None
            result["sample_derived"].append(record)
        if transformed is not None:
            ages = np.asarray([records[i]["age_months"] for i in subset], dtype=float)
            age_column = (ages - protocol["age_center_months"]) / protocol["age_scale_months"]
            for model in MODELS:
                columns, terms = [np.ones(len(subset)), age_column], ["intercept", parent.AGE_TERM]
                if model == "age_plus_both_markers":
                    columns.extend(transformed[gene] for gene in ("Adgre1", "Csf1r"))
                    terms.extend(f"log2_{gene}" for gene in ("Adgre1", "Csf1r"))
                fit = parent.unavailable_fit(set_id, omitted, model, len(subset), "unattempted", "")
                try:
                    fitted = parent.fit_point_ols(transformed["Cd38"], np.column_stack(columns), terms, ages, protocol)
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
    return parent.finalize_result(result, protocol)


def artifacts(result):
    generated = parent.artifacts(result)
    fields = ["set_id", "omitted_age_months", *parent.SAMPLE_FIELDS, parent.AGE_TERM,
              "library_total_count_estimate_exact", "median_ratio_size_factor"]
    for gene in GENES:
        fields.extend((f"{gene}_count_estimate_exact", f"{gene}_log2_normalized_plus_one"))
    generated["sample-derived.csv"] = table_csv(result["sample_derived"], fields)
    return generated


def provenance(args, protocol):
    dependencies = ["gse314817_descriptive.py", *parent.PROJECT_DEPENDENCIES]
    return {
        "public_freeze_commit": args.freeze_commit,
        "public_freeze_url": f"https://github.com/streamentry/OpenHypothesis/commit/{args.freeze_commit}",
        "protocol": file_digest(args.protocol), "plan": file_digest(args.plan), "sample_map": file_digest(args.samples),
        "engine": {"filename": "tools/gse314817_fractional_descriptive.py", **file_digest(Path(__file__))},
        "project_dependencies": {f"tools/{name}": file_digest(ROOT / "tools" / name) for name in dependencies},
        "parent": protocol["parent"], "numerical_runtime": parent.numerical_runtime(),
        "verification_tolerances": protocol["verification"],
    }


def argument_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, default=ANALYSIS_DIR / "protocol.json")
    parser.add_argument("--plan", type=Path, default=ANALYSIS_DIR / "plan.md")
    parser.add_argument("--samples", type=Path, default=PARENT_DIR / "samples.csv")
    parser.add_argument("--matrix", type=Path, default=ROOT / "data/raw/GSE314817" / parent.SOURCE_FILENAME)
    parser.add_argument("--output-dir", type=Path, default=ANALYSIS_DIR)
    parser.add_argument("--freeze-commit", required=True)
    parser.add_argument("--download", action="store_true", help="Restore a missing cache only if the frozen compressed checksum matches")
    parser.add_argument("--verify", action="store_true", help="Preserve all recorded outputs; offline unless --download is explicit")
    return parser


def read_recorded_execution(output_dir):
    execution = json.loads((Path(output_dir) / "execution.json").read_text())
    hashes = execution.get("output_hashes", {})
    if set(hashes) != set(parent.OUTPUT_NAMES) - {"execution.json"}:
        raise AnalysisError("verification", "Recorded output inventory changed")
    for name, digest in hashes.items():
        if file_digest(Path(output_dir) / name) != digest:
            raise AnalysisError("verification", f"Recorded output checksum changed: {name}")
    for key in ("strict_cohort_screen_passed", "inferential_intervals_or_p_values", "confirmatory_evidence", "upstream_matrix_redistributed"):
        if execution.get(key) is not False:
            raise AnalysisError("verification", f"Recorded interpretation invariant changed: {key}")
    command = execution.get("command")
    if (not isinstance(command, list) or not all(isinstance(part, str) for part in command)
            or command[:2] != ["python3", "tools/gse314817_fractional_descriptive.py"]):
        raise AnalysisError("verification", "Original command is missing")
    try:
        original = argument_parser().parse_args(command[2:])
    except SystemExit as error:
        raise AnalysisError("verification", "Original command cannot be parsed") from error
    if original.verify or original.freeze_commit != execution.get("provenance", {}).get("public_freeze_commit"):
        raise AnalysisError("verification", "Original command has the wrong freeze or verification mode")
    return execution


def main(argv=None):
    args = argument_parser().parse_args(argv)
    protocol = json.loads(args.protocol.read_text())
    validate_protocol(protocol)
    check_freezes(args.freeze_commit, args.protocol, args.plan, args.samples, protocol)
    prior = read_recorded_execution(args.output_dir) if args.verify else None
    if not args.verify:
        parent.ensure_new_outputs(args.output_dir)
    if parent.numerical_runtime() != protocol["runtime"]:
        raise AnalysisError("runtime", "Runtime differs from the frozen Python/NumPy/SciPy versions")
    identity = provenance(args, protocol)
    if args.verify and prior.get("provenance") != identity:
        raise AnalysisError("verification", "Exact source-document, code, freeze, parent or runtime provenance changed")
    pinned_source = {"filename": protocol["matrix_filename"], "url": protocol["matrix_url"],
                     "bytes": protocol["expected_matrix_bytes"], "sha256": protocol["expected_matrix_sha256"]}
    expected_source = json.loads((args.output_dir / "counts-source.json").read_text()) if args.verify else None
    if args.verify and expected_source.get("identity") != pinned_source:
        raise AnalysisError("verification", "Recorded source differs from the frozen full source identity")
    acquired = parent.acquire_matrix(args.matrix, protocol, download=args.download, expected_identity=pinned_source)
    source = {"schema_version": 1, "dataset": "GSE314817", "status": "available", "identity": acquired,
              "expected_matrix_bytes": protocol["expected_matrix_bytes"], "matrix_url": protocol["matrix_url"],
              "upstream_feature_export_identity_verified": False, "upstream_matrix_redistributed": False}
    records = []
    try:
        records = parent.read_samples(args.samples, protocol)
        counts, gene_indices, exact, schema = read_matrix(args.matrix, records, protocol)
        result = run_analysis(counts, records, gene_indices, exact, protocol)
        result["source_schema"] = schema
    except (AnalysisError, OSError, EOFError, ValueError, FloatingPointError, OverflowError, np.linalg.LinAlgError) as error:
        if not isinstance(error, AnalysisError):
            error = AnalysisError("execution_input", f"Input or numerical execution stopped: {error}")
        result = failure_result(error, records, protocol)
    result["provenance"], result["counts_source"] = identity, source
    generated = artifacts(result)
    if args.verify:
        if expected_source != source or prior.get("classification") != result["classification"]:
            raise AnalysisError("verification", "Source record or descriptive classification changed")
        verify_artifacts(args.output_dir, generated)
        compare_results(prior.get("completed_model_fits"), result["completed_model_fits"], "completed_model_fits",
                        protocol["verification"]["atol"], protocol["verification"]["rtol"])
        print(f"GSE314817 fractional descriptive check verified: {result['classification']}")
    else:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        generated["counts-source.json"] = json_text(source)
        for name, text in generated.items():
            with (args.output_dir / name).open("x", encoding="utf-8", newline="") as handle:
                handle.write(text)
        execution = {"executed_at_utc": datetime.now(timezone.utc).isoformat(),
                     "command": ["python3", "tools/gse314817_fractional_descriptive.py", *(sys.argv[1:] if argv is None else argv)],
                     "platform": platform.platform(), "provenance": identity,
                     "classification": result["classification"], "completed_model_fits": result["completed_model_fits"],
                     "output_hashes": {name: file_digest(args.output_dir / name) for name in generated},
                     "strict_cohort_screen_passed": False, "inferential_intervals_or_p_values": False,
                     "confirmatory_evidence": False, "upstream_matrix_redistributed": False}
        with (args.output_dir / "execution.json").open("x", encoding="utf-8", newline="") as handle:
            handle.write(json_text(execution))
        print(f"GSE314817 fractional descriptive check recorded: {result['classification']}; {result['completed_model_fits']} estimable fits")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AnalysisError, OSError, ValueError, KeyError) as error:
        print(f"GSE314817 fractional descriptive check failed: {error}", file=sys.stderr)
        sys.exit(1)
