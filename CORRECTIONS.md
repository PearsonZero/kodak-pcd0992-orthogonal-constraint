# Corrections — The Orthogonal Constraint (Technical Note, Paper III-N)

This document corrects and clarifies the historical Orthogonal Constraint repository. The archived version remains available in Git history (commit `4bb8bb9`), and the DOI 10.5281/zenodo.20148282 is retained; the contents of its archival record have not been re-examined in this correction. The file `baetzel_2026_orthogonal_constraint.pdf` and its name are unchanged. The README is the note's text of record and has been corrected in place; its historical version is recorded by SHA-256 and Git blob ID in `scripts/historical_manifest.sha256`. No archived measurement changes.

## 1. Principal findings

- **The empirical relationship reproduces.** From the 24 archived Paper III angle pairs: θ₃ = 1.003984 θ₂ − 2.372236, r = 0.9993354, R² = 0.998671, θ₂ > θ₃ in 24 of 24 images. The published equation (θ₃ = 1.004 × θ₂ − 2.372) reproduces at its published precision.
- **The archived PDF is not the note.** It is the April 29 pre-release draft of Paper III (§2).
- **Four descriptive values are not reproducible.** The published means and standard deviations of θ₂ and θ₃ are reproduced by no available convention and are inconsistent with the published regression (§4).
- **The geometric argument holds in a restricted case.** With the first principal axis on the normal of the Cb–Cr reference plane, θ₂ and θ₃ differ by a constant δ = 1.913438° on each branch. In general they are not constrained to one parameter, and the near-unit slope and the ordering are empirical properties of the corpus (§5).
- **Both chrominance angles carry information.** The recommendation to discard one chrominance predictor is not supported by Paper III's regressions (erratum 6).

## 2. The archived PDF

`baetzel_2026_orthogonal_constraint.pdf` (SHA-256 `7588e665…`, created April 29, 2026, eight pages) is titled *The Geometry of Misalignment*. It is a pre-release draft of the Paper III manuscript `baetzel_2026c_geometry_of_misalignment.pdf` (SHA-256 `6d75d8c0…`, created April 30, 2026). Table 1 is identical in the two versions; the draft-specific differences are listed in §6. The file has been unchanged since the repository's first commit, and no separate manuscript of the technical note is present in the repository. The file and its name are preserved, and the README is the note's text of record.

## 3. Errata (historical README)

| # | Location | Published | Corrected |
|---|---|---|---|
| 1 | Summary | The orthogonality of the KLT system with the near-orthogonal Cb–Cr pair "forces" θ₂ and θ₃ to co-vary at r = 0.999 | The correlation (0.9993354) is measured. Orthogonality does not force it (§5) |
| 2 | Summary | The misalignment space "has two effective degrees of freedom … not three" | A general orthonormal basis has three rotational degrees of freedom. Fixing the first principal axis on the Cb–Cr normal leaves one, not two (§5) |
| 3 | Finding 1 | The near-unit slope "confirms … both angles measure a single underlying chrominance-plane rotation"; it departs from 1.0 "because" the Cb–Cr pair sits at 88.1° | The near-unit slope is empirical. In the restricted case the 88.09° Cb–Cr angle produces a constant offset δ with a slope of exactly 1 on each branch, not a slope departure (§5) |
| 4 | Finding 2, table | Means 47.03° / 44.84°; SDs 15.49° / 15.46° | 46.79° / 44.60°; 15.65° / 15.73°. The published values are not reproducible (§4) |
| 5 | Finding 2, heading and text | "A BT.601 property, not an image property"; a "constant directional bias" that does not scale with magnitude (r = −0.108) | In the restricted case the magnitude δ is set by the reference coefficients; the branch and the departures from δ depend on the image. The difference ranges from 1.64° to 4.03° (SD 0.58°). r = −0.108 (p = 0.61) does not establish independence or a constant offset |
| 6 | Finding 3 | Retaining θ₂ and θ₃ is "theoretically incorrect"; θ₁ with one chrominance angle is "the correct predictor set"; opposing coefficients are "a multicollinearity artifact, not a real signal" | Paper III (errata 6–7): θ₁ with θ₂, θ₃ or their mean gives R² = 0.29–0.30, against 0.576 for all three angles; θ₂ and θ₃ without θ₁ give 0.546. Collinearity (pairwise VIF 752.5) prevents separate interpretation of the two coefficients; it does not show that their contrast is uninformative. These are in-sample fits, not validated predictions |
| 7 | The Geometric Argument | BT.601's chrominance pair is "approximately orthonormal"; the constraint is "dataset-independent … a property of orthonormal bases in ℝ³ generally" | The reference rows are not orthonormal (directed-row angles Cb–Cr 88.09°, Y–Cb 116.81°, Y–Cr 103.90°). Fixing the first principal axis on the Cb–Cr normal gives the restricted one-parameter configuration (§5). This is a sufficient condition; it is not established that no other configuration gives such a reduction |
| 8 | Data Sources | Per-image eigenvectors from Paper I | The published values reproduce from Paper III's archived angles, which were computed from Paper II's six-decimal eigenvectors. Paper I's four-decimal eigenvectors give an intercept of −2.369 (§4) |
| 9 | Series | Links to Papers I and II replaced by placeholders `(...)` in commit `f05bdfc` | Links restored |

**Clarification (not an erratum).** "Kodak PhotoCD Suite" is written as the Kodak Lossless True Color Image Suite (PCD0992), following the series convention. The title is retained.

## 4. Precision conventions

The note's statistics depend on the precision of the angles they are computed from. Three conventions are available. All use the full-range JFIF reference rows and sign-invariant acute angles. The archived Paper III angles (2 dp) are the canonical inputs: the published regression equation reproduces only on them.

| Statistic | Paper III archived angles (canonical) | Paper II eigenvectors, unrounded | Paper I eigenvectors, 4 dp | Historical README |
|---|---|---|---|---|
| Slope | 1.003984 | 1.003941 | 1.003930 | 1.004 |
| Intercept | −2.372236 | −2.369210 | −2.369320 | −2.372 |
| Pearson r | 0.9993354 | 0.9993353 | 0.9993339 | 0.999 |
| R² | 0.998671 | 0.998671 | 0.998668 | 0.999 |
| Mean θ₂ | 46.78625° | 46.78558° | 46.78574° | 47.03° |
| Mean θ₃ | 44.60042° | 44.60075° | 44.60030° | 44.84° |
| Sample SD θ₂ | 15.65358° | 15.65444° | 15.65464° | 15.49° |
| Sample SD θ₃ | 15.72640° | 15.72659° | 15.72664° | 15.46° |
| Minimum θ₂ | 23.89° | 23.89° | 23.89° | 23.89° |
| Maximum θ₂ | 79.75° | 79.75° | 79.75° | 79.75° |
| Minimum θ₃ | 21.98° | 21.98° | 21.98° | 21.98° |
| Maximum θ₃ | 76.95° | 76.95° | 76.95° | 76.95° |
| Mean θ₂ − θ₃ | 2.18583° | 2.18483° | 2.18544° | 2.19° |
| Sample SD θ₂ − θ₃ | 0.57666° | 0.57661° | 0.57722° | 0.58° |
| Minimum θ₂ − θ₃ | 1.64° | 1.64° | 1.65° | 1.64° |
| Maximum θ₂ − θ₃ | 4.03° | 4.03° | 4.04° | 4.03° |
| r(θ₂, θ₂ − θ₃) | −0.108150 | −0.106992 | −0.106590 | −0.108 |
| Pairwise VIF | 752.53 | 752.48 | 750.83 | — |
| θ₂ > θ₃ | 24 of 24 | 24 of 24 | 24 of 24 | 24 of 24 |

- **Provenance.** The 48 archived angles equal the unrounded Paper II angles rounded to 2 dp in 48 of 48 cases. Angles from the Paper I four-decimal eigenvectors round to the archived values in 37 of 48 cases, and give an intercept of −2.369 rather than the published −2.372.
- **Unreproducible values.** The historical means (47.03°, 44.84°) and standard deviations (15.49°, 15.46°) are not reproduced by any convention above, by the abbreviated Cb/Cr coefficients (−0.169, −0.331, 0.5; 0.5, −0.419, −0.081), by population rather than sample standard deviations, or by any subset obtained by removing one, two or three images.
- **Internal inconsistency.** For a least-squares line with intercept, slope = r × SD(θ₃)/SD(θ₂), so SD(θ₃)/SD(θ₂) = slope/r. With the published slope (1.004) and r (0.999) this ratio exceeds 1, so SD(θ₃) must exceed SD(θ₂). The historical README reports 15.49° > 15.46°. The historical values therefore cannot describe the population fitted by the historical regression.
- **Pairwise and three-predictor VIF.** The pairwise VIF (752.5) describes θ₂ and θ₃ alone. Paper III reports VIFs of 949 and 953 for the same angles in the three-predictor model with θ₁. The values describe different specifications and do not conflict.
- **Rounding sensitivity.** The first-order sensitivity of each statistic to the ±0.005° rounding of the archived angles (for example ±0.00058 in the slope and ±0.030 in the intercept) contains every difference between the canonical and the unrounded column. It characterizes precision only; the canonical values are checked exactly.

## 5. Geometric clarification

The KLT principal axes form an orthonormal basis. The reference directions are the normalized rows of the full-range JFIF matrix (Y: 0.299, 0.587, 0.114; Cb: −0.168736, −0.331264, 0.5; Cr: 0.5, −0.418688, −0.081312), which are not mutually orthogonal. Angles are acute and sign-invariant, θ = arccos(|e · b|), and principal axes are paired with reference rows in eigenvalue order as an analytical convention.

| Reference quantity | Value |
|---|---|
| Y–Cb angle (directed rows) | 116.8139° |
| Y–Cr angle (directed rows) | 103.8986° |
| Cb–Cr angle | 88.0866° |
| δ = 90° − Cb–Cr angle | 1.913438° |
| Normal n ↔ Y (acute) | 30.2791° |
| Counterexample θ₁, θ₂, θ₃ | 30.2791°, 0.0000°, 1.9134° |
| Rotation about PC2, ψ = 90°: θ₁, θ₂, θ₃ | 76.98°, 0.00°, 90.00° |

**Restricted case.** Let n = (Cb × Cr)/‖Cb × Cr‖, u = Cb and v = n × u. If PC1 = n, then PC2 = cos φ u + sin φ v and PC3 = ±(n × PC2), leaving one rotational degree of freedom. Then:

```
θ₂ = arccos |cos φ|        θ₃ = arccos |cos(φ + δ)|
```

- On the branch φ ∈ [−90°, −δ], θ₃ = θ₂ − δ.
- On the branch φ ∈ [0°, 90° − δ], θ₃ = θ₂ + δ.
- In the folding bands (−δ, 0) and (90° − δ, 90°), the difference passes between −δ and +δ.

On each branch the relationship has a slope of exactly 1 and a constant offset δ; it does not hold globally. The departure of the Cb–Cr angle from 90° therefore produces an offset, not a departure of the slope from unity. The verifier checks both expressions against direct vector angles on a grid of φ.

**General case.** An orthonormal basis has three rotational degrees of freedom.

- *Counterexample.* With PC2 = Cb, PC3 the normalized projection of Cr onto the plane perpendicular to PC2, and PC1 = PC2 × PC3, the basis is orthonormal and θ₂ = 0° < θ₃ = 1.9134°. PC1 is then the Cb–Cr normal, so this is the restricted case at φ = 0°, on the branch θ₃ = θ₂ + δ. It shows that θ₂ > θ₃ is not imposed by orthonormality and the reference coefficients.
- *Rotation about PC2.* Rotating PC1 and PC3 about PC2 = Cb by ψ keeps θ₂ = 0° while θ₃ rises continuously from 1.91° (ψ = 0°) to 90° (ψ = 90°). The two chrominance angles are therefore not constrained to one parameter.

**Kodak placement.** Computed from the Paper II six-decimal eigenvectors (commit `3e6354a`). The PC1–n distance is the acute angle. φ is the angle of the projection of PC2 onto the Cb–Cr plane, measured from u toward v, after PC2 is sign-flipped so that its u component is non-negative; it does not depend on eigenvector signs.

| Kodak placement (Paper II eigenvectors) | Value |
|---|---|
| PC1 ↔ n, range | 0.99° – 12.52° |
| PC1 ↔ n, mean | 5.35° |
| Signed φ, range | −79.52° to −23.87° |
| Images on the branch φ ∈ [−90°, −δ] | 24 of 24 |
| Smallest distance from a branch boundary | 10.48° |

All 24 images occupy the branch on which the restricted case gives θ₃ = θ₂ − δ. Because PC1 lies near n rather than on it, this is a descriptive placement: the images do not satisfy the restricted-case equation exactly, and their differences θ₂ − θ₃ range from 1.64° to 4.03° rather than equalling δ. These values are checked only in the verifier's optional Paper II comparison, because the archived Paper III angles do not contain eigenvectors. The mechanism that places the corpus in this regime, and whether other photographic populations share it, are not established here.

## 6. The draft PDF: differences from the published Paper III manuscript

Content shared with the published manuscript is covered by Paper III's [CORRECTIONS.md](https://github.com/PearsonZero/kodak-pcd0992-geometry-of-misalignment/blob/main/CORRECTIONS.md) (errata 1–10). The draft differs from it as follows.

1. **R² 0.578, 57.8% and 42.2% unexplained** (Abstract, §4.2, §5, §6). The three-angle regression on the archived 2-dp angles gives R² = 0.577822; on the unrounded angles it gives R² = 0.576397, the published 0.576. This is a precision distinction, not an error.
2. **Abstract:** "a 50° misalignment on the minor chrominance axes … causes more residual redundancy than a 5° error on the dominant luminance axis". This comparison of specific angles was not measured. The published abstract omits the figures.
3. **§4.1:** the dominant axis "necessarily" runs near luminance, which dye overlap and shared illumination "guarantee". Not measured; the published text says "typically".
4. **§5:** the relationship "has simply never been measured". Withdrawn, as in Paper III.
5. **§5:** greater sensitivity of near-degenerate images as the source of the unexplained variance. Not tested; absent from the published text.
6. **§4.2:** the misalignment dimensions "interact"; chrominance contributes "only when considered jointly" with luminance. See Paper III erratum 6.
7. **§4.4:** the Cb–Cr residual is "intrinsic to how BT.601 bisects the chroma plane". An interpretation, not a measurement, with the same status as in Paper III.
8. **Reference [6]** cites the draft itself. The published manuscript cites this technical note.

## 7. Verification

`scripts/verify_records.py` uses only the Python standard library. The core run verifies the canonical statistics and the reference geometry. The optional comparisons verify the additional results derived from eigenvectors. The Paper III regression results cited in erratum 6 and §8 rely on Paper III's verifier and are not recomputed here.

**Core checks (offline):**
- The 24 Paper III records in `upstream/paper3-19ab5ea/` match the SHA-256 and Git blob IDs in `upstream/paper3-19ab5ea.sha256`, whose header names the source repository, commit `19ab5ea` and path. The records are unchanged between Paper III commits `c4f259c` and `19ab5ea`.
- The PDF matches its historical hash. The historical README is checked against the Git object at `4bb8bb9` when the clone contains it, and otherwise reported as not checked; the working-tree README is not compared with the historical hash.
- Schema: image IDs; angles finite, within [0°, 90°] and stored at 2 dp.
- Every statistic in §4's canonical column, at its declared precision; the ordering count; every historical value either reproduced at its published precision or confirmed as unreproducible; the SD inconsistency.
- The reference geometry, the restricted-case expressions and branches, the counterexample and the rotation about PC2, from the coefficients alone.
- The 2-dp draft R².
- The tables and statements of this document and the README, each at its declared precision.

**Optional comparisons (reported separately):**
- `--paper2-dir`: the 24 Paper II records, hash-checked against `upstream/paper2-3e6354a.reference.sha256`; the 48 roundings; the unrounded column; its agreement with the canonical values within the rounding sensitivity; the unrounded draft R²; the Kodak placement table, including its independence of eigenvector signs.
- `--paper1-dir`: the 24 Paper I baseline records, hash-checked against `upstream/paper1-0deeacc.reference.sha256`; the four-decimal column.

`scripts/test_verify_records.py` runs a canonical pass and targeted failure cases on temporary copies, each of which must fail with its own check tag. Reports are written only to a new folder under `verification_output/`, outside `upstream/`, and any failure gives exit status 1.

## 8. Cross-paper agreement

- The 48 angles are Paper III's archived values (commit `19ab5ea`), reconstructed by Paper III's verifier from Paper II (commit `3e6354a`).
- The regression results cited in erratum 6 and the README (R² 0.576, 0.546 and 0.29–0.30; leave-one-out RMSE 12.07 against 9.47 percentage points; VIFs 949 and 953) are Paper III's verified values.
- The θ₂ and θ₃ ranges and standard deviations agree with Paper III's angular summary.

## 9. Interpretation

The note's empirical findings stand: an almost exactly linear relationship between θ₂ and θ₃ with a slope near unity, θ₂ > θ₃ in every image, a difference that is small relative to the variation of either angle, and severe collinearity between the two as predictors. These are properties of the 24 Kodak photographs. The geometry shows the conditions under which such a relationship is exact, and the Kodak records lie close to those conditions, but orthonormality alone does not produce it. The statements in the historical README that the relationship is a necessary, dataset-independent consequence of orthogonality, that the misalignment space has two degrees of freedom, and that one chrominance angle should be discarded are corrected above.

## 10. Not changed and deferred

- **Not changed:** the PDF and its name, the DOI and the title.
- **Deferred to the coordinated series-wide review:**
  - the contents and versioning of the Zenodo record
  - series navigation and citation harmonization
  - a sentence in the published Paper III manuscript (§4.3) comparing 5° and 50° rotation errors
- **Open research questions:** why the Kodak population lies near the restricted case, and whether other photographic populations do.
