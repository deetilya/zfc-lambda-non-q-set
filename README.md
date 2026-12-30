# A $\lambda$-set of reals that is not a $Q$-set

**Raditya Muhyidin Wijaya** · Independent Researcher · [ORCID 0009-0000-7625-6596](https://orcid.org/0009-0000-7625-6596)  
30 December 2026 · Preprint & Lean 4 Verification Release (`v1.0`)

The construction gives $E\subset X\subseteq\mathbb R$ of size $\mathfrak b$ in ZFC. Every countable subset of $X$ is relatively $G_\delta$. The finite-support set $E$ is relatively $F_\sigma$ but fails to be relatively $G_\delta$. This answers the consistency question of A. Marcone recorded in [Miller's Problem 11.16*, p. 15](https://people.math.wisc.edu/~awmille1/res/problems.pdf#page=15) and the first question in [MathOverflow 507641](https://mathoverflow.net/questions/507641/is-there-a-lambda-set-on-the-real-line-that-is-not-a-q-set). The separate question about the square of a scale is outside the scope of the proof.

## Reading guide

- [Paper](paper/manuscript.pdf) and [standalone TeX](paper/manuscript.tex). Sections 2–3 construct the scale and the paths. Section 4 separates a countable sample using the labels and tags. Section 5 finds a common infinite path in every prescribed countable family of open neighborhoods of $E$ and transfers the example to the real line. Section 6 and Tables 1–2 explain the formal proof.
- [Lean source](lean/ZfcLambdaNonQSet.lean) and [verification excerpt](lean/lean_audit.log). The proof is an exact copy of the verified source.
- [Python checks](code/verify.py) and [verification record](code/verification_log.txt). The record includes the full script output and the PDF build comparisons.
- [Compressed tar source](arxiv/zfc-lambda-non-q-set-arxiv.tar.gz) and [ZIP source](arxiv/zfc-lambda-non-q-set-arxiv.zip). Each archive contains only `manuscript.tex` at the root, with the bibliography included in the source. Both are private local files.
- [File digests](SHA256SUMS) cover all files except the manifest itself. Preserve line endings when copying the package.

The classical scale and initial-segment arguments are credited in the paper. The construction uses a fixed cofinal ladder for each admissible support. A second scale index determines the tags along that ladder. Unboundedness suffices for one path to meet the required neighborhoods. No priority claim is made.

## Reproduce the PDF

Use Tectonic 0.17.0 and the same TeX resources. From the package root in PowerShell run

```powershell
Set-Location paper
$env:SOURCE_DATE_EPOCH = '1798588800'
tectonic --keep-logs -Z deterministic-mode manuscript.tex
```

For either archive, extract into an empty directory and run the last two commands there. The epoch fixes the timestamp at 00:00 UTC on 30 December 2026. All three builds gave identical PDF bytes. Different font or TeX resources can change the digest.

```text
PDF SHA-256  0eeba0d7c914dd788acf11a7d1808de59522d43edf4f2b968ca4ac4237fde3fa
```

## Replay the independent checks

Run from the package root with Python 3.10 or newer. The script uses the standard library and requires no network access.

```text
python -B code/verify.py
```

The script compares every explicit top-level declaration with the corresponding TeX table row, including namespace, spelling, order and starting line. It checks the proof digest, verification excerpt, bibliography keys, references and archived source bytes. It enumerates the 4,095 nonempty increasing sequences chosen from 0 through 11 and tests the tag thresholds and first crossings. For the prefix implication it checks 576 assignments of neighborhood lengths against 27 streams, allowing the next token to be outside the finite alphabet. It tests both the exact-length recurrence in Lemma 5.1 and a variant using all shorter words and one extra coordinate. The finite tests illustrate the integer implications. The infinite and topological arguments are in the paper and the Lean file.

## Scope of formal verification

`LambdaExample.Scale.all_countable` and `LambdaExample.Scale.bad` establish the two relative statements on the same subspace. `LambdaExample.result` embeds that space into the real line, transports the witness, and derives uncountability. `OMA.solution` checks the requested type. The precise size of the example, the $F_\sigma$ description and the minimal-cardinality conclusions of Corollary 5.4 are proved in the article.

The accepted proof is UTF-8 with LF endings, 852 lines and 33,824 bytes.

```text
Lean SHA-256  65b7a91e6375c9b82c149a00ec75aa9e51b7df587063f31200078290e6df6e23
```

The audit excerpt combines the verbatim Lean 4.33.1 toolchain pin with the axiom line and the verdict field of the saved check. The proof-specific record has no compiler banner. The recorded dependency list for `OMA.solution` is exactly `[propext, Classical.choice, Quot.sound]`. The package checks compared the original bytes and the recorded result without rerunning Lean.

### Rechecking in Lean

The proof imports `OMAStatements.S_mo_507641`, which imports Mathlib. A fresh run requires the external statement module and matching Mathlib environment. The statement module and build cache are separate dependencies. The Mathlib revision and the digest of the LF-normalized interface are in the verification record. The statement module supplies a target with a placeholder body. Only the type of `OMA.S_mo_507641.main` is used. The audited proof has no placeholder dependency.

In an initialized Lean 4.33.1 Lake project with these imports built, place the preserved source in the project root and run

```text
lake env lean -o ZfcLambdaNonQSet.olean ZfcLambdaNonQSet.lean
```

For the type and axiom check, place the following in `Check.lean` beside the object file.

```lean
import ZfcLambdaNonQSet
example : type_of% @OMA.S_mo_507641.main := OMA.solution
#print axioms OMA.solution
```

Run `lake env lean Check.lean` with the project root also on `LEAN_PATH`.

## Disclosure of AI assistance

OpenAI Codex and Google Antigravity assisted with mathematical development, formalization, literature searches, computational checks and manuscript preparation. The human author, Raditya Muhyidin Wijaya, takes full responsibility for the mathematics, code, references and conclusions.
