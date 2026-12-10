[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20148282.svg)](https://doi.org/10.5281/zenodo.20148282)
# Technical Note: The Orthogonal Constraint on Chrominance Axis Misalignment

**Between KLT and BT.601 Axes in the Kodak Suite**

Jasmine Baetzel, 2026

> **Research status (December 2026).** This README is the text of record for the technical note. It has been corrected; the archived version remains in Git history (commit `4bb8bb9`), and the DOI 10.5281/zenodo.20148282 is retained. The file `baetzel_2026_orthogonal_constraint.pdf` is preserved unchanged. It is the April 29, 2026 pre-release draft of *The Geometry of Misalignment* (Paper III), superseded by the published Paper III manuscript, and is not a manuscript of this note. Corrections, the precision conventions and the geometric derivations are documented in [CORRECTIONS.md](CORRECTIONS.md). The scope of the verification is described under [Verification](#verification).

---

## Summary

This technical note examines the relationship between the PC2↔Cb and PC3↔Cr angular misalignments (θ₂ and θ₃) across the 24 photographs of the Kodak Lossless True Color Image Suite (PCD0992).

The two angles have a Pearson correlation of 0.999335 and follow the empirical regression θ₃ = 1.003984 θ₂ − 2.372236 (R² = 0.998671), calculated from the archived two-decimal angle measurements of Paper III. θ₂ exceeds θ₃ in all 24 photographs, with a mean difference of 2.186° and a sample standard deviation of 0.577°.

Within this corpus the two angles are therefore severely collinear as predictors (pairwise VIF 752.5). The geometry identifies a configuration in which such a relationship is exact: if the first principal axis lies on the normal of the plane spanned by the Cb and Cr reference directions, the two angles differ by a constant δ = 1.913438° on each branch of the in-plane rotation. In the Kodak records the first principal axis lies close to that normal. Orthonormality alone does not impose the relationship.

## Key Findings

### 1. Chrominance angles co-vary almost perfectly

The least-squares regression across all 24 images, on the archived two-decimal angles:

```
θ₃ = 1.003984 θ₂ − 2.372236 (r = 0.999335, R² = 0.998671, n = 24)
```

The slope is close to unity. Section [The Geometric Argument](#the-geometric-argument) shows that a unit slope with a constant offset is exact in a restricted geometric case. The near-unit slope observed here is an empirical property of the Kodak population.

### 2. θ₂ exceeds θ₃ in every image

θ₂ (PC2↔Cb) exceeds θ₃ (PC3↔Cr) in all 24 images:

| Statistic | θ₂ (PC2↔Cb) | θ₃ (PC3↔Cr) | θ₂ − θ₃ |
|-----------|-------------|-------------|----------|
| Mean | 46.79° | 44.60° | 2.19° |
| SD (sample) | 15.65° | 15.73° | 0.58° |
| Minimum | 23.89° | 21.98° | 1.64° |
| Maximum | 79.75° | 76.95° | 4.03° |

The difference is small relative to the variation of either angle, and its correlation with θ₂ is weak (r = −0.108, p = 0.61). A weak correlation does not establish that the difference is independent of θ₂ or constant: it ranges from 1.64° to 4.03° across the suite. In the restricted geometric case the magnitude of the offset is set by the reference coefficients; which side of the relationship an image falls on, and how far it departs from it, depend on the image.

### 3. Implications for regression on the angles

Because θ₂ and θ₃ are severely collinear in this corpus, the individual coefficients of a regression that includes both cannot be interpreted separately. Collinearity does not make their small difference uninformative. In Paper III's regression of BT.601 decorrelation efficiency on the angles, θ₁ with a single chrominance angle (θ₂, θ₃ or their mean) gives R² = 0.29–0.30, against 0.576 with all three angles, and θ₂ and θ₃ without θ₁ give 0.546. The contrast between the two chrominance angles therefore carries in-sample explanatory power. None of these fits is validated out of sample (Paper III: leave-one-out RMSE 12.07 percentage points against 9.47 in sample).

## The Geometric Argument

The KLT principal axes of an image form an orthonormal basis. The fixed reference directions are the normalized rows of the full-range JPEG/JFIF matrix derived from BT.601. They are not mutually orthogonal. Between the directed rows the angles are 116.81° (Y–Cb), 103.90° (Y–Cr) and 88.09° (Cb–Cr); as sign-invariant acute axis angles they are 63.19°, 76.10° and 88.09°. The misalignment angles are acute axis angles, θ = arccos(|e · b|) for unit vectors e and b, and principal axes are paired with reference rows in eigenvalue order.

**Restricted case.** Let n be the unit normal of the plane spanned by the Cb and Cr rows; n lies 30.28° from Y. If the first principal axis lies on n, the second and third principal axes rotate within the Cb–Cr plane, which leaves one rotational degree of freedom, the signed in-plane angle φ. With δ = 1.913438° (90° minus the Cb–Cr angle):

```
θ₂ = arccos |cos φ|        θ₃ = arccos |cos(φ + δ)|
```

On the branch φ ∈ [−90°, −δ] this gives θ₃ = θ₂ − δ, and on φ ∈ [0°, 90° − δ] it gives θ₃ = θ₂ + δ: a unit slope and a constant offset whose sign is set by the direction of rotation. Within the two folding bands of width δ near 0° and 90° the difference passes between these values. The 88.09° Cb–Cr angle therefore produces an offset, not a departure of the slope from unity.

**General case.** An orthonormal basis has three rotational degrees of freedom, and θ₂ and θ₃ are not constrained to a single parameter. With the second principal axis aligned to Cb (θ₂ = 0°), rotating the other two axes about it moves θ₃ continuously from 1.91° to 90°. The near-unit slope and the ordering θ₂ > θ₃ are therefore not consequences of orthonormality and the reference coefficients.

**The Kodak population.** In the Kodak records the first principal axis lies 0.99°–12.52° from n, and the projected in-plane angle φ of the second principal axis lies between −79.52° and −23.87° in all 24 images, on the branch where θ₃ = θ₂ − δ. Because the first principal axis is near n rather than on it, this placement is descriptive: the images occupy that branch without satisfying the restricted-case equation exactly. Why the corpus occupies this regime, and whether other photographic populations do, remain open questions.

## Data Sources

This note derives all measurements from previously published records. No new image processing was performed.

| Input | Source |
|-------|--------|
| Per-image angles θ₂ and θ₃ (2 dp) | [Baetzel (2026c)](https://github.com/PearsonZero/kodak-pcd0992-geometry-of-misalignment) — Paper III, computed from the six-decimal eigenvectors of Paper II |
| Per-image eigenvectors | [Baetzel (2026b)](https://github.com/PearsonZero/kodak-pcd0992-bt601-decorrelation-gap) — Paper II |
| Reference coefficients | Full-range JPEG/JFIF matrix derived from [ITU-R BT.601](https://www.itu.int/rec/R-REC-BT.601/) |

The angular misalignment formula is:

```
θᵢ = arccos( | eᵢ · bᵢ | )
```

where **eᵢ** is the *i*-th KLT eigenvector and **bᵢ** is the *i*-th reference row, both normalized to unit length. The absolute value accounts for sign ambiguity in eigenvector direction.

## Verification

```
python3 scripts/verify_records.py
```

The verifier uses only the Python standard library.

- **Core (offline):** the integrity and provenance of the 24 Paper III records stored in `upstream/paper3-19ab5ea/`; the canonical statistics computed from the archived angles at fixed precision; the reference geometry derived from the coefficients; the historical files; and the documentation values that depend on these.
- **Optional comparisons (hash-checked inputs):** the results derived from eigenvectors, namely the unrounded angles, the draft R² on unrounded angles and the Kodak placement relative to the Cb–Cr normal from Paper II (`--paper2-dir`), and the four-decimal convention from Paper I (`--paper1-dir`). Without these inputs the dependent values are reported as not checked.
- **Not recomputed here:** the Paper III regression results cited in Finding 3 (R² 0.576, 0.546 and 0.29–0.30; leave-one-out RMSE) rely on Paper III's verifier. Reports are written to a new folder under `verification_output/`. The failure-case tests run with `python3 scripts/test_verify_records.py`.

## Repository Contents

```
├── README.md
├── CORRECTIONS.md
├── baetzel_2026_orthogonal_constraint.pdf   ← pre-release draft of Paper III (historical)
├── scripts/
│   ├── verify_records.py
│   ├── test_verify_records.py
│   └── historical_manifest.sha256
└── upstream/
    ├── paper3-19ab5ea/                       ← 24 Paper III records (byte-identical)
    ├── paper3-19ab5ea.sha256
    ├── paper2-3e6354a.reference.sha256       ← for the optional Paper II comparison
    └── paper1-0deeacc.reference.sha256       ← for the optional Paper I comparison
```

## Series

1. **[Statistical Characterization](https://github.com/PearsonZero/kodak-pcd0992-statistical-characterization)** — Per-image KLT eigendecomposition of PCD0992
2. **[BT.601 Decorrelation Gap](https://github.com/PearsonZero/kodak-pcd0992-bt601-decorrelation-gap)** — BT.601 achieves 31.5%–82.3% of KLT optimum
3. **[The Geometry of Misalignment](https://github.com/PearsonZero/kodak-pcd0992-geometry-of-misalignment)** — Three-axis angular misalignment model (R² = 0.576)
   - ↳ **Technical Note: The Orthogonal Constraint** *(this repo)* — θ₂ and θ₃ co-vary at r = 0.9993

## Citation

```
J. Baetzel, "The Orthogonal Constraint on Chrominance Axis Misalignment Between KLT
and BT.601 Axes in the Kodak Suite," 2026.
https://github.com/PearsonZero/kodak-pcd0992-orthogonal-constraint
```

## License

This work is provided for academic and research purposes.

## Contact

info@jasminebaetzel.com
