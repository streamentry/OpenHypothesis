import assert from "node:assert/strict";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { test } from "node:test";
import { decompose, validateMouseRecords } from "./decompose.mjs";

function close(actual, expected, tolerance = 1e-10) {
  assert.ok(Number.isFinite(actual), `Non-finite result: ${actual}`);
  assert.ok(Math.abs(actual - expected) <= tolerance, `${actual} != ${expected}`);
}
function rows(pYoung = 20, mYoung = 2, pOld = 40, mOld = 2) {
  return ["young", "old"].flatMap((group, g) => Array.from({ length: 4 }, (_, i) => ({
    mouseId: `${group}-${i}`, group, totalCells: 100,
    macrophageCells: g ? pOld : pYoung, meanExpression: g ? mOld : mYoung,
  })));
}

test("finite assertion rejects NaN instead of silently passing", () => {
  assert.throws(() => close(NaN, 1));
  assert.throws(() => close(Infinity, 1));
});

test("known abundance-only, expression-only, and joint changes", () => {
  for (const [input, expected] of [
    [rows(20, 2, 40, 2), { total: 0.4, abundance: 0.4, expression: 0, covariance: 0 }],
    [rows(20, 2, 20, 4), { total: 0.4, abundance: 0, expression: 0.4, covariance: 0 }],
    [rows(20, 2, 40, 4), { total: 1.2, abundance: 0.6, expression: 0.6, covariance: 0 }],
  ]) {
    const result = decompose(input);
    for (const [name, value] of Object.entries(expected)) close(result[name], value);
    close(result.residual, 0);
  }
});

test("between-mouse covariance is retained rather than assigned to expression", () => {
  const input = rows(20, 2, 20, 2);
  input[4].macrophageCells = 40;
  input[4].meanExpression = 4;
  const result = decompose(input);
  close(result.covariance, 0.075);
  close(result.old.contribution, 0.7);
  close(result.total, result.abundance + result.expression + result.covariance);
});

test("unequal cell yields still give equal weights to independent mice", () => {
  const input = rows();
  input[0].totalCells = 10000;
  input[0].macrophageCells = 2000;
  close(decompose(input).total, 0.4);
});

test("group reversal and common-expression shift obey the estimand identities", () => {
  const input = rows();
  input[0].meanExpression = 3;
  input[1].macrophageCells = 30;
  input[5].meanExpression = 6;
  const a = decompose(input);
  const b = decompose(input.map(row => ({ ...row, group: row.group === "young" ? "old" : "young" })));
  for (const name of ["total", "abundance", "expression", "covariance"]) close(a[name], -b[name]);
  const shifted = decompose(input.map(row => ({ ...row, meanExpression: row.meanExpression + 10 })));
  close(shifted.abundance - a.abundance, 10 * (a.old.fraction - a.young.fraction));
  close(shifted.expression, a.expression);
  close(shifted.covariance, a.covariance);
  close(shifted.residual, 0);
});

test("large finite means do not overflow merely while summing or averaging", () => {
  const result = decompose(rows(20, 1e308, 40, 1e308));
  close(result.abundance / 1e308, 0.2);
  close(result.expression, 0);
  close(result.young.expression / 1e308, 1);
  assert.doesNotThrow(() => JSON.stringify(result));
});

for (const [name, transform, pattern] of [
  ["not an array", () => ({}), /array/],
  ["missing observations", () => [], /four independent mice/],
  ["duplicate IDs", input => input.map(row => ({ ...row, mouseId: "same" })), /unique/],
  ["whitespace ID", input => { input[0].mouseId = " id "; return input; }, /whitespace/],
  ["unknown group", input => { input[0].group = "middle"; return input; }, /age group/],
  ["nonfinite expression", input => { input[0].meanExpression = NaN; return input; }, /finite/],
  ["negative expression", input => { input[0].meanExpression = -1; return input; }, /nonnegative/],
  ["string expression", input => { input[0].meanExpression = "2"; return input; }, /finite/],
  ["fractional cell count", input => { input[0].macrophageCells = 20.5; return input; }, /cell counts/],
  ["excess macrophages", input => { input[0].macrophageCells = 101; return input; }, /cell counts/],
  ["unsafe cell count", input => { input[0].totalCells = Number.MAX_SAFE_INTEGER + 1; return input; }, /cell counts/],
  ["zero denominator", input => { input[0].totalCells = 0; return input; }, /cell counts/],
  ["low macrophage count", input => { input[0].macrophageCells = 19; return input; }, /20 macrophages/],
  ["too few mice", input => input.slice(1), /four independent mice/],
  ["invented zero-cell mean", input => { input[0].macrophageCells = 0; return input; }, /meanExpression: null/],
]) {
  test(`rejects ${name}`, () => assert.throws(() => decompose(transform(rows())), pattern));
}

test("zero-macrophage mice can be recorded but cannot yield a conditional primary estimate", () => {
  const input = rows();
  input[0].macrophageCells = 0;
  input[0].meanExpression = null;
  assert.doesNotThrow(() => validateMouseRecords(input));
  assert.throws(() => decompose(input), /20 macrophages/);
});

test("CLI emits finite JSON for valid input and an error exit for invalid input", () => {
  const directory = mkdtempSync(join(tmpdir(), "oh-decompose-"));
  try {
    const file = join(directory, "mice.json");
    const cli = fileURLToPath(new URL("./decompose.mjs", import.meta.url));
    writeFileSync(file, JSON.stringify(rows()));
    let result = spawnSync(process.execPath, [cli, file], { encoding: "utf8" });
    assert.equal(result.status, 0, result.stderr);
    close(JSON.parse(result.stdout).total, 0.4);
    writeFileSync(file, "[null]");
    result = spawnSync(process.execPath, [cli, file], { encoding: "utf8" });
    assert.equal(result.status, 1);
    assert.equal(result.stdout, "");
    assert.match(result.stderr, /mouse objects/);
    result = spawnSync(process.execPath, [cli], { encoding: "utf8" });
    assert.equal(result.status, 1);
    assert.match(result.stderr, /Usage:/);
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});
