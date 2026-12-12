import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

// One record per mouse; normalized expression must be on a common linear scale.
// The calculator is descriptive and does not validate the biological design.
export function decompose(rows) {
  if (!Array.isArray(rows)) throw new TypeError("Expected an array of mouse records");
  const ids = new Set();
  for (const r of rows) {
    if (!r || typeof r.mouseId !== "string" || !r.mouseId.trim() || ids.has(r.mouseId)) throw new Error("Each mouse must have one unique nonempty ID");
    ids.add(r.mouseId);
    if (!["young", "old"].includes(r.group)) throw new Error("Unknown age group");
    if (!Number.isSafeInteger(r.totalCells) || !Number.isSafeInteger(r.macrophageCells) || r.macrophageCells < 20 || r.totalCells < r.macrophageCells) throw new Error("Invalid cell counts or fewer than 20 macrophages; primary analysis not feasible");
    if (!Number.isFinite(r.meanExpression) || r.meanExpression < 0) throw new Error("Expression must be finite and nonnegative");
  }
  const mean = xs => xs.reduce((a, b) => a + b, 0) / xs.length;
  function summarize(group) {
    const rs = rows.filter(r => r.group === group);
    if (rs.length < 4) throw new Error("Need at least four independent mice per group; this is a feasibility floor, not a power guarantee");
    const p = rs.map(r => r.macrophageCells / r.totalCells);
    const m = rs.map(r => r.meanExpression);
    const fraction = mean(p), expression = mean(m), contribution = mean(p.map((x, i) => x * m[i]));
    return { n: rs.length, fraction, expression, contribution, covariance: contribution - fraction * expression };
  }
  const young = summarize("young"), old = summarize("old");
  const abundance = (old.fraction - young.fraction) * (old.expression + young.expression) / 2;
  const expression = (old.expression - young.expression) * (old.fraction + young.fraction) / 2;
  const covariance = old.covariance - young.covariance;
  const total = old.contribution - young.contribution;
  return {young, old, total, abundance, expression, covariance, margin: abundance - Math.abs(expression) - Math.abs(covariance), residual: total - abundance - expression - covariance};
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    if (process.argv.length !== 3) throw new Error("Usage: node tools/decompose.mjs mice.json");
    const result = decompose(JSON.parse(readFileSync(process.argv[2], "utf8")));
    console.log(JSON.stringify(result, null, 2));
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
