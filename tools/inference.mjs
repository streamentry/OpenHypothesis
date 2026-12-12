import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import {
  componentsFromGroups, decompose, MIN_MACROPHAGE_CELLS,
  MIN_MICE_PER_GROUP, validateMouseRecords,
} from "./decompose.mjs";

export const REQUIRED_SENSITIVITIES = Object.freeze([
  "cellRecoveryAndDepth", "alternateLabelMapping",
  "withinMacrophagePseudobulk", "alternateNormalization",
]);
const ENDPOINTS = ["total", "margin", "abundance", "expression", "covariance"];
const DESIGN_ATTESTATIONS = [
  "allEligibleMiceIncluded", "linearNormalizationVerified",
  "labelsIndependentOfCd38", "metadataVerified", "biologicalReplicatesVerified",
];
const validText = value => typeof value === "string" && value.trim() === value && value.length > 0 &&
  !/^(unknown|na|n\/a|n\.a\.?|nan|none|null|undefined|missing|not[-_ ]?available|\.|-)$/i.test(value);
const groupRows = rows => ({
  young: rows.filter(row => row.group === "young"),
  old: rows.filter(row => row.group === "old"),
});

// These checks establish necessary design conditions. Caller attestations and
// referenced review artifacts are not independently verified by the software.
export function assessEligibility(rows, design = {}) {
  validateMouseRecords(rows);
  if (!design || typeof design !== "object" || Array.isArray(design)) throw new TypeError("design must be an object");
  const issues = [];
  const add = (code, message) => issues.push({ code, message });
  const groups = groupRows(rows);
  for (const group of ["young", "old"]) {
    if (groups[group].length < MIN_MICE_PER_GROUP) add("insufficient_mice", `${group}: fewer than four independent mice`);
  }
  const low = rows.filter(row => row.macrophageCells < MIN_MACROPHAGE_CELLS).map(row => row.mouseId);
  if (low.length) add("low_macrophage_count", `Do not exclude these mice: fewer than 20 macrophages in ${low.join(", ")}`);
  const metadataComplete = rows.every(row =>
    ["female", "male"].includes(row.sex) && validText(row.batch) &&
    ["droplet", "facs"].includes(row.assay) && row.tissue === "liver" &&
    row.ageMonths === (row.group === "young" ? 3 : 24));
  if (!metadataComplete) add("metadata_invalid", "Every mouse requires verified sex, batch, one supported assay, liver tissue, and 3/24-month age matching its group");
  const assays = [...new Set(rows.map(row => row.assay))];
  if (assays.length > 1) add("mixed_assays", "Assays must be analyzed separately; this tool will not pool their point estimates");

  const strata = [];
  if (metadataComplete && rows.length && groups.young.length && groups.old.length) {
    const sexes = [...new Set(rows.map(row => row.sex))].sort();
    for (const sex of sexes) {
      const ys = groups.young.filter(row => row.sex === sex);
      const os = groups.old.filter(row => row.sex === sex);
      strata.push({ sex, young: ys.length, old: os.length });
      if (ys.length < 2 || os.length < 2) {
        add("sparse_age_sex_stratum", `${sex}: require at least two mice in each age arm; absent overlap is confounding`);
      }
      // Cross-products avoid floating equality issues for proportional designs.
      if (ys.length * groups.old.length !== os.length * groups.young.length) {
        add("unequal_sex_composition", "Equal-mouse weighting does not adjust unequal age-group sex proportions; no post hoc reweighting is performed");
      }
      const batches = [...new Set([...ys, ...os].map(row => row.batch))].sort();
      for (const batch of batches) {
        const y = ys.filter(row => row.batch === batch).length;
        const o = os.filter(row => row.batch === batch).length;
        if (!y || !o) add("age_batch_confounding", `${sex}/${batch}: batch lacks one age arm`);
        else if (y * os.length !== o * ys.length) {
          add("unequal_batch_composition", `${sex}/${batch}: batch proportions differ across ages; an explicit adjusted design is needed`);
        }
      }
    }
  }
  if (!validText(design.planRef)) add("plan_unverified", "A frozen pre-outcome plan reference is required");
  for (const key of DESIGN_ATTESTATIONS) {
    if (design[key] !== true) add("unverified_design", `Required caller attestation missing: ${key}`);
  }
  return { eligible: issues.length === 0, issues, counts: { young: groups.young.length, old: groups.old.length }, strata, assays };
}

function randomGenerator(seed) {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6D2B79F5) >>> 0;
    let value = state;
    value = Math.imul(value ^ (value >>> 15), value | 1);
    value ^= value + Math.imul(value ^ (value >>> 7), value | 61);
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
}

// Linear interpolation between order statistics (R type 7 / NumPy default).
function quantile(sorted, probability) {
  const position = (sorted.length - 1) * probability;
  const index = Math.floor(position);
  const fraction = position - index;
  if (fraction === 0) return sorted[index];
  return sorted[index] * (1 - fraction) + sorted[index + 1] * fraction;
}

function interval(values, coverage) {
  const sorted = [...values].sort((a, b) => a - b);
  const tail = (1 - coverage) / 2;
  return { lower: quantile(sorted, tail), upper: quantile(sorted, 1 - tail), coverage, method: "percentile-linear-interpolation" };
}

function sensitivitySummary(sensitivities) {
  if (!sensitivities || typeof sensitivities !== "object" || Array.isArray(sensitivities)) throw new TypeError("sensitivities must be an object");
  return REQUIRED_SENSITIVITIES.map(name => {
    const record = sensitivities[name];
    if (!record) return { name, status: "not-run", artifact: null };
    if (typeof record !== "object" || !["passed", "failed", "not-run"].includes(record.status)) {
      throw new Error(`Invalid sensitivity status for ${name}`);
    }
    if (record.status !== "not-run" && !validText(record.artifact)) {
      throw new Error(`Completed sensitivity ${name} needs an evidence artifact reference`);
    }
    return { name, status: record.status, artifact: record.artifact ?? null };
  });
}

export function infer(rows, options = {}) {
  if (!options || typeof options !== "object" || Array.isArray(options)) throw new TypeError("options must be an object");
  const unknown = Object.keys(options).filter(key => !["resamples", "seed", "design", "sensitivities"].includes(key));
  if (unknown.length) throw new Error(`Unknown options: ${unknown.join(", ")}`);
  const { resamples = 10000, seed = 20261212, design = {}, sensitivities = {} } = options;
  if (!Number.isSafeInteger(resamples) || resamples < 1000 || resamples > 100000) throw new RangeError("resamples must be an integer from 1000 to 100000");
  if (!Number.isSafeInteger(seed) || seed < 0 || seed > 0xFFFFFFFF) throw new RangeError("seed must be an unsigned 32-bit integer");
  const gate = assessEligibility(rows, design);
  const sensitivityChecks = sensitivitySummary(sensitivities);
  const ordered = [...rows].sort((a, b) => a.mouseId < b.mouseId ? -1 : a.mouseId > b.mouseId ? 1 : 0);
  const groups = groupRows(ordered);
  // Even a descriptive conditional mean is undefined when no macrophages were
  // captured. Retain that mouse and report the failure; do not replace its mean.
  const canDescribe = groups.young.length > 0 && groups.old.length > 0 &&
    ordered.every(row => row.macrophageCells > 0) && gate.assays.length <= 1;
  const point = canDescribe ? componentsFromGroups(groups.young, groups.old) : null;
  const result = {
    method: "OH-0001 equal-mouse symmetric decomposition; age/sex-stratified mouse percentile bootstrap",
    settings: { resamples, seed, primaryCoverage: 0.975, jointNominalCoverage: 0.95, exploratoryCoverage: 0.95 },
    gate, point, intervals: null, exploratoryIntervals: null,
    bootstrapDiagnostics: null, leaveOneOut: null, sensitivityChecks,
    classification: "inconclusive", status: "descriptive-only",
    interpretation: "Design is ineligible or unverified; point estimates do not support or contradict the hypothesis.",
    limitations: [
      "Caller attestations and sensitivity artifact references are not verified by this calculator.",
      "Resampling observed mice is approximate; small cohorts and absolute-value margins can give poorly calibrated intervals.",
      "97.5% marginal intervals target a nominal 95% Bonferroni joint level; bootstrap validity is not guaranteed.",
      "Age/sex stratification preserves observed group weights; it does not adjust an imbalanced design or establish causation.",
      "Captured-cell RNA contributions are not absolute tissue abundance, enzyme activity, NAD concentration, or clinical effects.",
    ],
  };
  if (!gate.eligible) return result;
  // Recheck primary thresholds through the public point-estimate interface.
  result.point = decompose(ordered);
  const random = randomGenerator(seed);
  const strata = new Map();
  for (const row of ordered) {
    const key = `${row.group}/${row.sex}`;
    if (!strata.has(key)) strata.set(key, []);
    strata.get(key).push(row);
  }
  const draws = Object.fromEntries(ENDPOINTS.map(endpoint => [endpoint, []]));
  let maxAbsoluteResidual = 0;
  for (let iteration = 0; iteration < resamples; iteration++) {
    const sample = { young: [], old: [] };
    for (const key of [...strata.keys()].sort()) {
      const stratum = strata.get(key);
      for (let i = 0; i < stratum.length; i++) {
        const row = stratum[Math.floor(random() * stratum.length)];
        sample[row.group].push(row);
      }
    }
    // The same draw supplies every component, retaining within-mouse p,m
    // dependence and cross-component uncertainty. No cell-level resampling.
    const estimate = componentsFromGroups(sample.young, sample.old);
    for (const endpoint of ENDPOINTS) draws[endpoint].push(estimate[endpoint]);
    maxAbsoluteResidual = Math.max(maxAbsoluteResidual, Math.abs(estimate.residual));
  }
  result.intervals = Object.fromEntries(["total", "margin"].map(name => [name, interval(draws[name], 0.975)]));
  result.exploratoryIntervals = Object.fromEntries(["abundance", "expression", "covariance"].map(name => [name, interval(draws[name], 0.95)]));
  const degeneracy = ENDPOINTS.filter(name => draws[name].every(value => value === draws[name][0]));
  result.bootstrapDiagnostics = { completedResamples: resamples, maxAbsoluteResidual, constantEndpoints: degeneracy };
  const omissions = ordered.map(omitted => {
    const retained = ordered.filter(row => row !== omitted);
    const retainedGroups = groupRows(retained);
    const estimate = componentsFromGroups(retainedGroups.young, retainedGroups.old);
    return {
      omittedMouseId: omitted.mouseId, group: omitted.group, sex: omitted.sex,
      total: estimate.total, margin: estimate.margin,
      losesPositivePrediction: estimate.total <= 0 || estimate.margin <= 0,
    };
  });
  // LOO is a point-estimate influence diagnostic, never a new eligible study.
  result.leaveOneOut = { method: "equal-mouse deletion diagnostic; no reweighting or interval refit", omissions,
    allRetainPositivePrediction: omissions.every(row => !row.losesPositivePrediction) };
  result.status = "intervals-computed";
  const { total, margin } = result.intervals;
  const failedSensitivity = sensitivityChecks.some(check => check.status === "failed");
  const allSensitivitiesPassed = sensitivityChecks.every(check => check.status === "passed");
  const constantPrimary = degeneracy.includes("total") || degeneracy.includes("margin");
  if (constantPrimary) {
    result.interpretation = "At least one primary bootstrap endpoint is constant; uncertainty is degenerate, so classification remains inconclusive.";
  } else if (failedSensitivity) {
    result.interpretation = "A prespecified sensitivity failed; the primary intervals alone cannot settle the hypothesis.";
  } else if (total.upper <= 0 || margin.upper < 0) {
    result.classification = "contradiction";
    result.interpretation = "A primary interval contradicts its directional prediction, conditional on the supplied design evidence and bootstrap limitations.";
  } else if (total.lower > 0 && margin.lower > 0 && result.leaveOneOut.allRetainPositivePrediction && allSensitivitiesPassed) {
    result.classification = "support";
    result.interpretation = "Both primary lower bounds are positive and the recorded sensitivities pass; support is conditional and restricted to the captured-cell estimand.";
  } else {
    result.interpretation = "The complete support rule is unmet: intervals, leave-one-out robustness, and all recorded sensitivities must pass. This is not evidence of absence.";
  }
  return result;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    if (process.argv.length !== 3) throw new Error("Usage: node tools/inference.mjs analysis-input.json");
    const input = JSON.parse(readFileSync(process.argv[2], "utf8"));
    if (!input || typeof input !== "object" || Array.isArray(input)) throw new TypeError("Input must be an object containing rows, options, design, and sensitivities");
    const unknown = Object.keys(input).filter(key => !["rows", "options", "design", "sensitivities"].includes(key));
    if (unknown.length) throw new Error(`Unknown input fields: ${unknown.join(", ")}`);
    const options = input.options ?? {};
    if (!options || typeof options !== "object" || Array.isArray(options) || Object.keys(options).some(key => !["resamples", "seed"].includes(key))) {
      throw new TypeError("Input options may contain only resamples and seed");
    }
    const result = infer(input.rows, { ...options, design: input.design ?? {}, sensitivities: input.sensitivities ?? {} });
    console.log(JSON.stringify(result, null, 2));
    if (!result.gate.eligible) process.exitCode = 2;
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
