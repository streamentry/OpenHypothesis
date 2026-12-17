# Why only one integer matrix fits this particular model

**OH-0002 · 18 December 2026 · post-outcome mathematical check · draft**

This argument was developed **after** the [prespecified compatibility test](plan.md) passed. It introduces no additional fit, transformation or parameter search. It concerns the decimal file, a specified mathematical map and explicit error bounds. The [second implementation](../../../../tools/certify_gse291420_scale.py) checks the numerical premises using integer and rational arithmetic. Its [record](exact-check.json) can be regenerated without the primary code.

## Claim and domain

Fix the 51,810 by 45 table X of nonnegative decimal numbers in the pinned file. Take any nonnegative integer matrix with these exact rows and columns, each entry at most B = 2,147,483,647. Use all rows positive in all 45 columns, with no external control set. The size factor for each column is the exponential of the median log ratio to the row geometric mean. For even reference counts take the arithmetic mean of the two central log ratios. Divide each column by its size factor and perform no other transformation or recentering.

There is **exactly one** such integer matrix with defined positive factors whose output Y satisfies, entry by entry,

`|X − Y| ≤ a + r Y`, where `a = 10⁻¹⁰` and `r = 10⁻¹²`.

The statement concerns the ideal real-valued formula and the written decimal tokens. It does not assert uniqueness under other algorithms, sets of input genes or samples, error bounds or rounding models. The conditional spot budget is unnecessary for the proof.

## Existence by exact comparison

The odd-row units u and nearest integers K are determined using exact rational comparisons. The checker verifies the bound `|X/u − K| ≤ a + r K` and the zero, sign and integer constraints for every cell. It reconstructs the same candidate hash as the first program.

For each all-positive row i and column j, compute the rational number

`P[i,j] = K[i,j]^45 / product over l of K[i,l]`.

It is the 45th power of the row ratio. Sorting these fractions gives the same ordering as sorting log ratios. For a given column let p and q be its central values in this order, duplicating the center if the length is odd. The mathematical factor s satisfies `s^90 = p q`. This includes the even case of 11,308 reference rows.

Each positive observed x and candidate k forces `s ≥ k(1−r)/(x+a)` and, when x exceeds a, `s ≤ k(1+r)/(x−a)`. Intersect the bounds over all rows. A zero entry has k = 0 and passes directly. Test membership of s in the intersection by raising the nonnegative endpoints to power 90 and comparing with p q. Also check the factor against 1/u by the frozen criterion. No logarithms, approximate roots or floating-point comparisons enter this certificate. All 45 intersections and factor checks pass.

## Every alternative must be a columnwise integer multiple

Work in one column and let M be the largest candidate integer there. The checker establishes u ≥ 0.39 and M ≥ 10 for every column. In fact, the smallest M is 40,717. The anchor u occurs as an observed entry, with K equal to one there.

Assume another valid integer matrix L has output Y. Denote the output at the anchor by v. Write m for its corresponding integer in L. For every entry x and its output y, the tolerance implies

`|y−x| ≤ δ(x) = (a + r x)/(1−r)`.

Consequently v is positive and m is a positive integer. Within the column all entries share a divisor, so `L[i] = m y/v`. Write k for the candidate entry, q for x/u, and `h = δ(u)/u`. Using `v ≥ u(1−h)` and adding and subtracting x and k u gives

`|L[i] − m k| / m ≤ [δ(x)/u + |q−k| + k h] / (1−h)`.

The bound includes zeros. Substitute `|q−k| ≤ a + r k`, `q ≤ a + (1+r) k`, and `δ(x)/u = (a/u + r q)/(1−r)`. The right side is bounded by `c0 + c1 k`, with

- `c0 = [(a/u + r a)/(1−r) + a] / (1−h)`
- `c1 = [r(1+r)/(1−r) + r + h] / (1−h)`.

Both coefficients are below `c = 4 × 10⁻¹⁰` even at u = 0.39, their worst allowed case. Thus the error is bounded by `m D`, where `D = c(1+M)`. At the largest candidate entry, `m(M−D) ≤ B`. This gives a single bound for all entries,

`|L[i] − m k| ≤ B D/(M−D) ≤ B × (1.1 c)/(1−1.1 c) < 1`.

The second inequality uses M ≥ 10. Both quantities being compared are integers, so they must be equal. This reasoning holds in each column separately. In particular the set of all-positive rows is unchanged.

## The normalization fixes the remaining multipliers

Let G be the geometric mean of the 45 positive integer multipliers m[j]. Row geometric means scale by G. All log ratios in column j shift by the same amount, `log(m[j]) − log(G)`. Thus the alternative size factor is `s[j] m[j]/G` and the alternative normalized table is exactly G times the candidate's normalized table.

Both outputs must fit the same positive anchor u. They lie in `[u−δ(u), u+δ(u)]`, so their ratio is at most `(1+h)/(1−h)`. Even at u = 0.39 the 45th power of that upper bound is less than two. But `G^45` is a positive integer, the product of all multipliers. It must be one. Each multiplier is therefore one.

## What would invalidate the inference

A producer could use external factors, recentering, sample-specific offsets, fractional assignments, a different set of reference genes, another set of libraries, a subsequent rescaling or another export precision. The argument gives no assurance that the producer worked inside the model. Even an identical original integer table would leave the upstream choice of reads, handling of overlaps and aggregation procedure unidentified. A competing integer table that passes this same exact formula and tolerance would directly refute the claim and should be reported with its input identity and a reproducible check.
