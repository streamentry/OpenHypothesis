import assert from "node:assert/strict";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { test } from "node:test";
import { assessEligibility, infer, REQUIRED_SENSITIVITIES } from "./inference.mjs";

// Every number and evidence reference in these fixtures is synthetic.
function records(perGroup = 8) {
  return ["young", "old"].flatMap((group, g) => Array.from({ length: perGroup }, (_, i) => ({
    mouseId: `synthetic-${group}-${i}`, group, totalCells: 1000,
    macrophageCells: (g ? 600 : 200) + i * 8,
    meanExpression: 2 + (i % 3) * 0.03,
    ageMonths: g ? 24 : 3, tissue: "liver", assay: "droplet",
    sex: i % 2 ? "female" : "male", batch: "synthetic-shared-batch",
  })));
}
const design = {
  planRef: "synthetic-test-plan-not-a-real-study",
  allEligibleMiceIncluded: true, linearNormalizationVerified: true,
  labelsIndependentOfCd38: true, metadataVerified: true, biologicalReplicatesVerified: true,
};
const sensitivities = Object.fromEntries(REQUIRED_SENSITIVITIES.map(name => [name, {
  status: "passed", artifact: `synthetic-test-only/${name}`,
}]));
const options = { resamples: 1000, seed: 20261212, design, sensitivities };
const hasCode = (result, code) => result.gate.issues.some(issue => issue.code === code);

test("default 10000 resamples implement the complete conditional support rule on synthetic data", () => {
  const result = infer(records(), { design, sensitivities });
  assert.equal(result.settings.resamples, 10000);
  assert.equal(result.settings.seed, 20261212);
  assert.equal(result.bootstrapDiagnostics.completedResamples, 10000);
  assert.equal(result.settings.primaryCoverage, 0.975);
  assert.equal(result.intervals.total.coverage, 0.975);
  assert.equal(result.intervals.margin.coverage, 0.975);
  assert.ok(result.intervals.total.lower > 0);
  assert.ok(result.intervals.margin.lower > 0);
  assert.equal(result.classification, "support");
  assert.equal(result.leaveOneOut.omissions.length, 16);
  assert.ok(result.bootstrapDiagnostics.maxAbsoluteResidual < 1e-12);
});

test("fixed seed is reproducible and independent of input order", () => {
  const input = records();
  const result = infer(input, options);
  assert.deepEqual(infer([...input].reverse(), options), result);
  assert.deepEqual(infer(input, options), result);
  assert.notDeepEqual(infer(input, { ...options, seed: 17 }).intervals, result.intervals);
});

test("retains each mouse's p,m dependence in all bootstrap components", () => {
  const input = records(4).map(row => ({ ...row, sex: "male" }));
  const fractions = [20, 40, 50, 100, 25, 50, 80, 100];
  for (let i = 0; i < input.length; i++) {
    input[i].totalCells = 100;
    input[i].macrophageCells = fractions[i];
    input[i].meanExpression = 100 / fractions[i];
  }
  const result = infer(input, options);
  assert.equal(result.point.total, 0);
  assert.equal(result.intervals.total.lower, 0);
  assert.equal(result.intervals.total.upper, 0);
  assert.ok(result.bootstrapDiagnostics.constantEndpoints.includes("total"));
  assert.equal(result.classification, "inconclusive");
});

test("original cohort floor blocks a 4-young/2-old design without excluding mice", () => {
  const input = records(4).filter(row => row.group === "young" || row.mouseId.endsWith("-0") || row.mouseId.endsWith("-1"));
  const result = infer(input, options);
  assert.ok(hasCode(result, "insufficient_mice"));
  assert.equal(result.gate.counts.old, 2);
  assert.equal(result.intervals, null);
  assert.equal(result.bootstrapDiagnostics, null);
  assert.equal(result.classification, "inconclusive");
  assert.equal(result.status, "descriptive-only");
  assert.equal(result.point.old.n, 2);
});

test("low-cell and zero-macrophage mice are retained as a feasibility failure", () => {
  const input = records();
  input[0].macrophageCells = 19;
  let result = infer(input, options);
  assert.ok(hasCode(result, "low_macrophage_count"));
  assert.equal(result.gate.counts.young, 8);
  assert.equal(result.intervals, null);
  input[0].macrophageCells = 0;
  input[0].meanExpression = null;
  result = infer(input, options);
  assert.equal(result.point, null);
  assert.equal(result.classification, "inconclusive");
});

test("unverified animal identity blocks pooled sample labels", () => {
  const input = records();
  input[0].mouseId = "synthetic-pooled-8/9";
  const result = infer(input, { ...options, design: { ...design, biologicalReplicatesVerified: false } });
  assert.ok(hasCode(result, "unverified_design"));
  assert.equal(result.intervals, null);
});

for (const [name, edit, code] of [
  ["missing metadata", input => { delete input[0].batch; }, "metadata_invalid"],
  ["unknown batch", input => { input[0].batch = "unknown"; }, "metadata_invalid"],
  ["incorrect age", input => { input[0].ageMonths = 18; }, "metadata_invalid"],
  ["different tissue", input => { input[0].tissue = "kidney"; }, "metadata_invalid"],
  ["mixed assays", input => { input[0].assay = "facs"; }, "mixed_assays"],
  ["unequal sex proportions", input => { input[0].sex = "female"; }, "unequal_sex_composition"],
  ["age-batch confounding", input => { for (const row of input) row.batch = row.group; }, "age_batch_confounding"],
  ["unequal batch proportions", input => {
    for (const row of input) row.batch = "batch-a";
    input[0].batch = "batch-b";
    input[8].batch = "batch-b";
    input[10].batch = "batch-b";
  }, "unequal_batch_composition"],
  ["one mouse in a sex stratum", input => {
    for (const row of input) row.sex = "male";
    input[0].sex = "female";
    input[8].sex = "female";
  }, "sparse_age_sex_stratum"],
]) {
  test(`blocks inference for ${name}`, () => {
    const input = records();
    edit(input);
    const result = infer(input, options);
    assert.ok(hasCode(result, code), JSON.stringify(result.gate.issues));
    assert.equal(result.intervals, null);
    assert.equal(result.classification, "inconclusive");
    if (code === "mixed_assays") assert.equal(result.point, null);
  });
}

test("balanced single-sex study keeps its restricted estimand", () => {
  const input = records().map(row => ({ ...row, sex: "male" }));
  const result = infer(input, options);
  assert.equal(result.gate.eligible, true);
  assert.deepEqual(result.gate.strata, [{ sex: "male", young: 8, old: 8 }]);
});

test("design attestations are required before any inference", () => {
  const result = infer(records(), { resamples: 1000 });
  assert.equal(result.intervals, null);
  assert.ok(hasCode(result, "plan_unverified"));
  assert.ok(hasCode(result, "unverified_design"));
});

test("common missing-value sentinels cannot pass as batch, plan, or sensitivity evidence", () => {
  for (const marker of ["NaN", "NONE", "null", "undefined", ".", "-", "N.A."]) {
    const input = records().map(row => ({ ...row, batch: marker }));
    const batchResult = infer(input, options);
    assert.ok(hasCode(batchResult, "metadata_invalid"), marker);
    assert.equal(batchResult.intervals, null);
    const planResult = infer(records(), { ...options, design: { ...design, planRef: marker } });
    assert.ok(hasCode(planResult, "plan_unverified"), marker);
    assert.equal(planResult.intervals, null);
    assert.throws(() => infer(records(), { ...options, sensitivities: {
      ...sensitivities, alternateNormalization: { status: "passed", artifact: marker },
    } }), /artifact/);
  }
});

test("positive intervals cannot imply support while sensitivities are missing or fail", () => {
  let result = infer(records(), { ...options, sensitivities: {} });
  assert.ok(result.intervals.margin.lower > 0);
  assert.equal(result.classification, "inconclusive");
  result = infer(records(), { ...options, sensitivities: {
    ...sensitivities, alternateNormalization: { status: "failed", artifact: "synthetic-test-only/failure" },
  } });
  assert.equal(result.classification, "inconclusive");
  assert.match(result.interpretation, /sensitivity failed/);
});

test("negative total upper interval contradicts the prespecified direction", () => {
  const input = records().map(row => ({ ...row, macrophageCells: row.group === "young" ? row.macrophageCells + 500 : row.macrophageCells - 400 }));
  const result = infer(input, options);
  assert.ok(result.intervals.total.upper < 0);
  assert.equal(result.classification, "contradiction");
});

test("leave-one-out exposes a single-mouse influence reversal", () => {
  const input = records().map(row => ({ ...row, macrophageCells: row.group === "young" ? 500 : 490 }));
  input[8].macrophageCells = 1000;
  const result = infer(input, options);
  const omission = result.leaveOneOut.omissions.find(row => row.omittedMouseId === input[8].mouseId);
  assert.equal(omission.losesPositivePrediction, true);
  assert.equal(result.leaveOneOut.allRetainPositivePrediction, false);
  assert.notEqual(result.classification, "support");
});

test("rejects unsafe controls and unsupported sensitivity attestations", () => {
  for (const bad of [{ resamples: 0 }, { resamples: 1001.5 }, { resamples: Infinity }, { seed: -1 }, { seed: 2 ** 32 }, { seed: "12" }, { typo: true }]) {
    assert.throws(() => infer(records(), { ...options, ...bad }));
  }
  assert.throws(() => infer(records(), { ...options, sensitivities: { alternateNormalization: { status: "passed" } } }), /artifact/);
  assert.throws(() => assessEligibility(records(), []), /object/);
  assert.throws(() => infer(records(), { ...options, sensitivities: [] }), /object/);
});

test("CLI distinguishes valid output, ineligible design, and malformed input", () => {
  const directory = mkdtempSync(join(tmpdir(), "oh-inference-"));
  try {
    const file = join(directory, "analysis.json");
    const cli = fileURLToPath(new URL("./inference.mjs", import.meta.url));
    const input = { rows: records(), options: { resamples: 1000, seed: 20261212 }, design, sensitivities };
    writeFileSync(file, JSON.stringify(input));
    let result = spawnSync(process.execPath, [cli, file], { encoding: "utf8" });
    assert.equal(result.status, 0, result.stderr);
    assert.equal(JSON.parse(result.stdout).classification, "support");
    input.design = {};
    writeFileSync(file, JSON.stringify(input));
    result = spawnSync(process.execPath, [cli, file], { encoding: "utf8" });
    assert.equal(result.status, 2);
    assert.equal(JSON.parse(result.stdout).classification, "inconclusive");
    writeFileSync(file, "{invalid json");
    result = spawnSync(process.execPath, [cli, file], { encoding: "utf8" });
    assert.equal(result.status, 1);
    assert.equal(result.stdout, "");
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});
