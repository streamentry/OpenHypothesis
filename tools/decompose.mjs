import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

export const MIN_MICE_PER_GROUP = 4;
export const MIN_MACROPHAGE_CELLS = 20;

// Validate observations separately from feasibility thresholds so a failed
// threshold can be reported without silently dropping the mouse.
export function validateMouseRecords(rows) {
  if (!Array.isArray(rows)) throw new TypeError("Expected an array of mouse records");
  const ids = new Set();
  for (const row of rows) {
    if (!row || typeof row !== "object" || Array.isArray(row)) throw new TypeError("Expected mouse objects");
    if (typeof row.mouseId !== "string" || !row.mouseId.trim() || row.mouseId !== row.mouseId.trim() || ids.has(row.mouseId)) {
      throw new Error("Each mouse must have one unique nonempty ID without surrounding whitespace");
    }
    ids.add(row.mouseId);
    if (!["young", "old"].includes(row.group)) throw new Error("Unknown age group");
    if (!Number.isSafeInteger(row.totalCells) || row.totalCells <= 0 ||
        !Number.isSafeInteger(row.macrophageCells) || row.macrophageCells < 0 || row.macrophageCells > row.totalCells) {
      throw new Error("Invalid cell counts");
    }
    if (row.macrophageCells === 0) {
      if (row.meanExpression !== null) throw new Error("Zero macrophages require meanExpression: null, not an invented mean");
    } else if (!Number.isFinite(row.meanExpression) || row.meanExpression < 0) {
      throw new Error("Expression must be finite and nonnegative");
    }
  }
}

// Scaling before summation prevents overflow when the mean is representable.
function mean(values) {
  let sum = 0;
  let correction = 0;
  for (const value of values) {
    const adjusted = value / values.length - correction;
    const next = sum + adjusted;
    correction = (next - sum) - adjusted;
    sum = next;
  }
  return sum;
}

function summarize(rows) {
  if (!Array.isArray(rows) || rows.length === 0) throw new Error("Both groups must contain observations");
  const fractions = [];
  const expressions = [];
  for (const row of rows) {
    const fraction = row.macrophageCells / row.totalCells;
    if (!Number.isFinite(fraction) || fraction <= 0 || fraction > 1 ||
        !Number.isFinite(row.meanExpression) || row.meanExpression < 0) {
      throw new Error("A conditional expression mean requires observed macrophages and finite measurements");
    }
    fractions.push(fraction);
    expressions.push(row.meanExpression);
  }
  const fraction = mean(fractions);
  const expression = mean(expressions);
  const contribution = mean(fractions.map((p, i) => p * expressions[i]));
  const covariance = mean(fractions.map((p, i) => (p - fraction) * (expressions[i] - expression)));
  return { n: rows.length, fraction, expression, contribution, covariance };
}

// Numerical primitive for validated bootstrap/leave-one-out records. Repeated
// mouse objects are intentional draws, never new biological replicates. This
// does NOT enforce eligibility or unique IDs: use decompose() or infer().
export function componentsFromGroups(youngRows, oldRows) {
  const young = summarize(youngRows);
  const old = summarize(oldRows);
  const abundance = (old.fraction - young.fraction) * (old.expression / 2 + young.expression / 2);
  const expression = (old.expression - young.expression) * (old.fraction / 2 + young.fraction / 2);
  const covariance = old.covariance - young.covariance;
  const total = old.contribution - young.contribution;
  const margin = abundance - Math.abs(expression) - Math.abs(covariance);
  const residual = total - abundance - expression - covariance;
  const result = { young, old, total, abundance, expression, covariance, margin, residual };
  for (const value of [...Object.values(young), ...Object.values(old), total, abundance, expression, covariance, margin, residual]) {
    if (!Number.isFinite(value)) throw new RangeError("Numerical overflow: a derived estimate is not finite");
  }
  return result;
}

export function decompose(rows) {
  validateMouseRecords(rows);
  if (rows.some(row => row.macrophageCells < MIN_MACROPHAGE_CELLS)) {
    throw new Error("Fewer than 20 macrophages; primary analysis not feasible (do not exclude the mouse)");
  }
  const young = rows.filter(row => row.group === "young");
  const old = rows.filter(row => row.group === "old");
  if (young.length < MIN_MICE_PER_GROUP || old.length < MIN_MICE_PER_GROUP) {
    throw new Error("Need at least four independent mice per group; this is a feasibility floor, not a power guarantee");
  }
  return componentsFromGroups(young, old);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    if (process.argv.length !== 3) throw new Error("Usage: node tools/decompose.mjs mice.json");
    console.log(JSON.stringify(decompose(JSON.parse(readFileSync(process.argv[2], "utf8"))), null, 2));
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
