# Changelog

This file records all differences between the canonical dataset in `ct-benchmark` (`data/*.jsonl`) and the original prompt/solution text files in [`kolibri-math-benchmark`](https://github.com/nimarasekh/kolibri-math-benchmark).

## Extraction and minor prompt clarifications

- **37 / 40 prompts** (`e1`–`e2`, `e4`–`e10`, `m1`–`m3`, `m5`–`m10`, `h1`–`h10`, `v1`, `v3`–`v10`) are preserved **byte-for-byte verbatim** from `kolibri-math-benchmark/prompts/*.txt`.
- **3 / 40 prompts** (`e3`, `m4`, `v2`) received minor wording or LaTeX clarifications to eliminate ambiguity or non-standard macros.
- **40 / 40 gold integer answers** are **unchanged** (`0` answer modifications).
- Written prose explanations (`solutions/*s.txt`) are not included in `ct-benchmark`; only the integer `answer` extracted from each `Answer: INTEGER` line is stored.
- These exact patches are encoded in `PROMPT_PATCHES` inside [`scripts/build_jsonl.py`](scripts/build_jsonl.py) so regenerating `data/*.jsonl` from an unmodified checkout of `kolibri-math-benchmark` reproduces the dataset deterministically.

### Summary

| ID | File | Type | Answer changed? | Summary |
|---|---|---|---|---|
| `e3` | `data/easy.jsonl` | Notation clarity | No (`7`) | Explicitly label the maps `f : X -> Z` and `g : Y -> Z` before referring to `f^{-1}` and `g^{-1}`. |
| `m4` | `data/medium.jsonl` | Ambiguity fix | No (`3`) | Specify that the resulting square commutes (ruling out the non-commutative diamond with two distinct composites `0 -> 3`, which would give `9` instead of `3`). |
| `v2` | `data/very_hard.jsonl` | LaTeX + ambiguity fix | No (`35`) | Replace custom macro `\Cat_\infty` with standard `\mathrm{Cat}_\infty`, and specify that `F` is induced via `B(-)` from the group action $\mathbb{Z}^2 \to \operatorname{Aut}(\mathbb{Z}^4)$ (fixing the canonical split action rather than an arbitrary class in $H^2(\mathbb{Z}^2;\mathbb{Z}^4) \cong \mathbb{Z}/35$). |

---

### Exact prompt diffs

#### `e3` (`data/easy.jsonl`, answer: `7`)

**Reason:** The original prompt referenced `f^{-1}` and `g^{-1}` without labeling the arrows in `X -> Z <- Y`.

```diff
 In Set, let
-X -> Z <- Y
-with Z = {0,1}. Suppose
+f : X -> Z and g : Y -> Z
+be maps with Z = {0,1}. Suppose
 |f^{-1}(0)| = 2, |f^{-1}(1)| = 1,
 and
 |g^{-1}(0)| = 3, |g^{-1}(1)| = 1.
```

#### `m4` (`data/medium.jsonl`, answer: `3`)

**Reason:** The original wording (*"with the evident composites"*) did not explicitly force the two composites `0 -> 1 -> 3` and `0 -> 2 -> 3` to be equal. Without commutativity, `(Lan_j F)(3)` is the coproduct `F(1) ⨿ F(2)` (`9` elements) rather than the intended pushout `F(1) ⨿_{F(0)} F(2)` (`3` elements).

```diff
 Let C be the category
 0 -> 1,    0 -> 2,
 and let D be obtained from C by adjoining an object 3 and arrows
 1 -> 3,    2 -> 3
-with the evident composites. Let j : C -> D be the inclusion.
+such that the resulting square commutes. Let j : C -> D be the inclusion.
```

#### `v2` (`data/very_hard.jsonl`, answer: `35`)

**Reason:**
1. `\Cat_\infty` was the only non-standard LaTeX macro across `v1`–`v10`; replacing it with `\mathrm{Cat}_\infty` ensures clean rendering in standard LaTeX/MathJax/KaTeX viewers.
2. Unpointed functors $F : B\mathbb{Z}^2 \to \mathrm{Cat}_\infty$ with $F(*) = B\mathbb{Z}^4$ and induced $\pi_1$-actions $(M, N)$ correspond to group extensions $1 \to \mathbb{Z}^4 \to G \to \mathbb{Z}^2 \to 1$ classified by $H^2(\mathbb{Z}^2; \mathbb{Z}^4) \cong \mathbb{Z}/35$; specifying that $F$ is induced via $B(-)$ from $\mathbb{Z}^2 \to \operatorname{Aut}(\mathbb{Z}^4)$ selects the intended split functor (torsion order `35`).

```diff
 Define a functor
 \[
-F:C\longrightarrow \Cat_\infty
+F:C\longrightarrow \mathrm{Cat}_\infty
 \]
 by
 \[
-F(*)=B\mathbb Z^4.
+F(*)=B\mathbb Z^4,
 \]
-The actions of \(p\) and \(q\) on \(\mathbb Z^4\) are given respectively by the commuting automorphisms
+induced via \(B(-)\) from the group action \(\mathbb Z^2\to\operatorname{Aut}(\mathbb Z^4)\) in which the actions of \(p\) and \(q\) on \(\mathbb Z^4\) are given respectively by the commuting automorphisms
```
