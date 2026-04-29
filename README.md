# Technical Note: The Orthogonal Constraint on Chrominance Axis Misalignment

**Between KLT and BT.601 Axes in the Kodak Suite**

Jasmine Baetzel, 2026

---

## Summary

The three angular misalignments between an image's KLT eigenvectors and BT.601's fixed row vectors are not independent. The strict orthogonality of the KLT system, combined with the near-orthogonality of BT.601's chrominance pair (Cb↔Cr at 88.1°), forces the two chrominance-axis misalignments (θ₂ and θ₃) to co-vary at *r* = 0.999 across all 24 images of the Kodak PhotoCD Suite.

**The misalignment space has two effective degrees of freedom—one luminance angle and one chrominance angle—not three.**

Any regression that retains both θ₂ and θ₃ as independent predictors is overparameterized with respect to the geometric degrees of freedom and will exhibit coefficient instability due to near-perfect collinearity.

## Key Findings

### 1. Chrominance Angles Co-vary at *r* = 0.999

The OLS regression across all 24 images:

```
θ₃ = 1.004 × θ₂ − 2.372     (R² = 0.999, n = 24)
```

The slope of 1.004 (near unity) confirms the theoretical prediction: both angles measure a single underlying chrominance-plane rotation. The slope deviates from exactly 1.0 because BT.601's row vectors are not perfectly orthonormal—the Cb↔Cr pair sits at 88.1° rather than 90°.

### 2. The Asymmetry Is a BT.601 Property, Not an Image Property

θ₂ (PC2↔Cb) exceeds θ₃ (PC3↔Cr) in all 24 images without exception:

| Statistic | θ₂ (PC2↔Cb) | θ₃ (PC3↔Cr) | θ₂ − θ₃ |
|-----------|-------------|-------------|----------|
| Mean      | 47.03°      | 44.84°      | 2.19°    |
| SD        | 15.49°      | 15.46°      | 0.58°    |
| Min       | 23.89°      | 21.98°      | 1.64°    |
| Max       | 79.75°      | 76.95°      | 4.03°    |

The offset does not scale with misalignment magnitude (*r* = −0.108). This constant directional bias traces to the asymmetric coefficient structure of BT.601's chrominance rows—Cb weights blue heavily, Cr weights red—not to any property of the images themselves.

### 3. Correct Parameterization for Regression

The correct predictor set for any regression of decorrelation efficiency on angular misalignment is:

- **θ₁** (PC1↔Y luminance misalignment)
- **One chrominance angle**: either θ₂, θ₃, or the arithmetic mean φ = (θ₂ + θ₃) / 2

Retaining both θ₂ and θ₃ as independent predictors is theoretically incorrect with respect to the geometric degrees of freedom. In practice, this allows the regression to distribute the chrominance effect across two variables with large coefficients of opposite sign—a multicollinearity artifact, not a real signal.

## The Geometric Argument

In any orthonormal system, once the primary axis is fixed, the remaining two axes are confined to the plane perpendicular to it. Both the KLT (exactly orthonormal) and BT.601's chrominance pair (approximately orthonormal at 88.1°) obey this constraint. The misalignment between the two chrominance planes therefore reduces to a single rotational degree of freedom: how much one plane is rotated relative to the other around the approximately shared luminance direction.

This constraint is **dataset-independent**—it is a property of orthonormal bases in ℝ³ generally. The Kodak results demonstrate an empirical regime where the approximation becomes numerically near-perfect.

## Data Sources

This paper derives all measurements from two previously published datasets. No new image processing was performed.

| Input | Source |
|-------|--------|
| Per-image eigenvectors | [Baetzel (2026a)](https://github.com/PearsonZero/kodak-pcd0992-statistical-characterization) — Paper I |
| BT.601 coefficient matrix | [ITU-R BT.601-7](https://www.itu.int/rec/R-REC-BT.601/) (2011) |
| Per-image decorrelation efficiency | [Baetzel (2026b)](https://github.com/PearsonZero/kodak-pcd0992-bt601-decorrelation-gap) — Paper II |

The angular misalignment formula is:

```
θᵢ = arccos( | eᵢ · bᵢ | )
```

where **eᵢ** is the *i*-th KLT eigenvector and **bᵢ** is the *i*-th BT.601 row vector, both normalized to unit length. The absolute value accounts for sign ambiguity in eigenvector direction.

## Repository Contents

```
├── README.md
└── PDF_baetzel_2026_orthogonal_constraint.pdf
```

## Series

This is a technical note in the series on per-image decorrelation analysis of the Kodak Lossless True Color Image Suite:

1. **[Statistical Characterization](https://github.com/PearsonZero/kodak-pcd0992-statistical-characterization)** — Per-image PCA eigendecomposition of PCD0992
2. **[BT.601 Decorrelation Gap](https://github.com/PearsonZero/kodak-pcd0992-bt601-decorrelation-gap)** — Per-image BT.601 efficiency measured against KLT ceiling
3. **The Orthogonal Constraint** *(this repo)* — Geometric constraint on chrominance axis misalignment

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
