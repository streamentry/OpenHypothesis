# Computational tools

Requires Node.js 20+; no third-party dependencies. Run from the repository root:

```sh
npm test
npm run decompose -- path/to/mice.json
```

Input: a JSON array, exactly one object per independent mouse, with fields mouseId (unique string), group ("young" or "old"), totalCells, macrophageCells, meanExpression (linear normalized mean within macrophages). All eligible mice must be accounted for in the upstream plan. Synthetic example row (not a real observation):

```json
{"mouseId":"synthetic-01","group":"young","totalCells":100,"macrophageCells":20,"meanExpression":2}
```

Four mice per group minimum; at least 20 macrophages per mouse. These are feasibility checks, not power guarantees. Outputs are point estimates of abundance, expression and covariance components, dominance margin, group summaries and numerical residual. No statistical inference, normalization, QC, or real data are included. See research/analyses/OH-0001/plan.md.
