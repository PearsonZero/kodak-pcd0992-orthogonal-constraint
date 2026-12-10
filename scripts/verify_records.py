#!/usr/bin/env python3
"""
Read-only verification of the Orthogonal Constraint technical note.

The note's measurements are the 24 θ₂ (PC2↔Cb) and θ₃ (PC3↔Cr) angle
pairs archived by Paper III. Byte-identical copies of those records are
stored in `upstream/paper3-19ab5ea/`. The script does not read images.

CORE CHECKS (offline, no other inputs):

  1. Population and integrity: exactly the 24 Paper III records, each
     matching the SHA-256 and Git blob SHA-1 in
     upstream/paper3-19ab5ea.sha256, whose header must name the source
     repository, commit and path.
  2. Historical files (scripts/historical_manifest.sha256): the
     manuscript PDF must be unchanged. The README was corrected, so its
     historical version is checked against the Git object at the base
     commit when this is a Git clone that contains it; otherwise that
     check is reported as skipped. The working-tree README is never
     compared with the historical hash.
  3. Schema: image IDs, finite angles in [0°, 90°] stored at 2 dp, and
     efficiencies stored at 1 dp.
  4. Statistics: the archived 2-dp angles are the exact inputs. The
     least-squares line θ₃ = a + bθ₂, r, R², means, sample SDs, minima
     and maxima, the difference statistics, r(θ₂, θ₂ − θ₃), the
     pairwise VIF and the ordering count are compared with the declared
     canonical values at fixed, declared precision.
  5. Historical values: every value published in the historical README
     either equals the canonical value at its published precision or is
     documented as unreproducible. The four unreproducible values must
     not be reproduced, and the published SD ordering is tested against
     the published slope and correlation.
  6. Reference geometry, from the full-range JFIF (BT.601-derived)
     coefficients alone: the reference-row angles; the Cb–Cr plane
     normal n and its angle to Y; δ = 90° − (Cb–Cr angle); the
     restricted case PC1 = n, where θ₂ = arccos|cos φ| and
     θ₃ = arccos|cos(φ + δ)| are checked against direct vector angles
     on a grid, with θ₃ = θ₂ − δ on φ ∈ [−90°, −δ], θ₃ = θ₂ + δ on
     φ ∈ [0°, 90° − δ] and a different difference inside the folding
     bands; the counterexample PC2 = Cb; and the rotation about PC2.
  7. The draft-manuscript R² on the archived 2-dp angles.
  8. Documentation: tables and statements in README.md and
     CORRECTIONS.md are compared with the computed values. Each value
     must be printed at its declared precision; fewer decimals fail.

OPTIONAL COMPARISONS (reported separately):

  --paper2-dir DIR  The 24 Paper II records (a Paper II checkout, its
                    `PDF and JSON/` folder, or any folder holding the 24
                    files), hash-checked against
                    upstream/paper2-3e6354a.reference.sha256. Checks that
                    the archived angles equal the unrounded angles from
                    the 6-dp eigenvectors rounded to 2 dp, the unrounded
                    statistics, their agreement with the canonical
                    values within the propagated rounding tolerance, the
                    unrounded draft R², and the Kodak placement relative
                    to the Cb–Cr normal (PC1–n angle, signed in-plane
                    angle φ of PC2 and its branch).
  --paper1-dir DIR  The 24 Paper I baseline records, hash-checked against
                    upstream/paper1-0deeacc.reference.sha256, for the
                    4-dp eigenvector convention.

When an optional input is not supplied, the documentation values that
depend on it are reported as not checked; this is not a failure.

PRECISION. The canonical checks use the archived angles exactly. The
first-order sensitivity of each statistic to the ±0.005° rounding of the
48 angles (sum of |∂f/∂xᵢ| × 0.005, derivatives numerical, enlarged by
5%) is reported, and is used only to compare the unrounded values with
the canonical ones. It never relaxes a canonical check.

Conventions: vectors normalized; acute sign-invariant angles
θ = arccos(|e·b|) in degrees, argument clipped to [0, 1];
n = (Cb × Cr)/‖Cb × Cr‖; u = Cb, v = n × u; φ is the angle of the
projection of PC2 onto the Cb–Cr plane, measured from u toward v, after
PC2 is sign-flipped so that its u component is non-negative, so φ does
not depend on eigenvector signs.

The report is written only to a new or empty folder outside upstream/.
Any failure gives exit status 1.

Usage: python3 scripts/verify_records.py [--paper2-dir DIR]
       [--paper1-dir DIR] [--output DIR]
"""

import argparse
import datetime
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
IDS = [f"kodim{i:02d}" for i in range(1, 25)]
N = 24
H = 0.005  # half-unit of the archived 2-dp angles

BASE_COMMIT = "4bb8bb9162756080f8b9a36a2a205d51611108e3"
UPSTREAM = {
    "paper3": dict(manifest="upstream/paper3-19ab5ea.sha256",
                   source="PearsonZero/kodak-pcd0992-geometry-of-misalignment",
                   commit="19ab5ea4669c1a00735a624e1fecefb8f6c41954",
                   path="PDF and JSON/", suffix="_geometry.json"),
    "paper2": dict(manifest="upstream/paper2-3e6354a.reference.sha256",
                   source="PearsonZero/kodak-pcd0992-bt601-decorrelation-gap",
                   commit="3e6354afe2f14238fffcbb549285d4dfb0604e40",
                   path="PDF and JSON/", suffix="_gap_analysis.json"),
    "paper1": dict(manifest="upstream/paper1-0deeacc.reference.sha256",
                   source="PearsonZero/kodak-pcd0992-statistical-characterization",
                   commit="0deeacc112d300ca737bc2a42cff2ea63deb04c9",
                   path="baseline/", suffix="_stats.json"),
}
PAPER3_DIR = "upstream/paper3-19ab5ea"

# Full-range JPEG/JFIF coefficients derived from BT.601 (rows Y, Cb, Cr).
BT601 = [[0.299, 0.587, 0.114],
         [-0.168736, -0.331264, 0.5],
         [0.5, -0.418688, -0.081312]]

# Statistic key, documentation label, declared precision (decimal places).
STATS = [
    ("slope", "Slope", 6), ("intercept", "Intercept", 6),
    ("r", "Pearson r", 7), ("r2", "R²", 6),
    ("m2", "Mean θ₂", 5), ("m3", "Mean θ₃", 5),
    ("s2", "Sample SD θ₂", 5), ("s3", "Sample SD θ₃", 5),
    ("min2", "Minimum θ₂", 2), ("max2", "Maximum θ₂", 2),
    ("min3", "Minimum θ₃", 2), ("max3", "Maximum θ₃", 2),
    ("md", "Mean θ₂ − θ₃", 5), ("sd", "Sample SD θ₂ − θ₃", 5),
    ("dmin", "Minimum θ₂ − θ₃", 2), ("dmax", "Maximum θ₂ − θ₃", 2),
    ("rd", "r(θ₂, θ₂ − θ₃)", 6), ("vif", "Pairwise VIF", 2),
    ("count", "θ₂ > θ₃", None),
]
DP = {k: d for k, _, d in STATS}

# Canonical values from the archived 2-dp angles, at declared precision.
CANONICAL = {
    "slope": "1.003984", "intercept": "-2.372236", "r": "0.9993354", "r2": "0.998671",
    "m2": "46.78625", "m3": "44.60042", "s2": "15.65358", "s3": "15.72640",
    "min2": "23.89", "max2": "79.75", "min3": "21.98", "max3": "76.95",
    "md": "2.18583", "sd": "0.57666", "dmin": "1.64", "dmax": "4.03",
    "rd": "-0.108150", "vif": "752.53", "count": "24",
}

# Values published in the historical README (commit 4bb8bb9).
HISTORICAL = {
    "slope": "1.004", "intercept": "-2.372", "r": "0.999", "r2": "0.999",
    "m2": "47.03", "m3": "44.84", "s2": "15.49", "s3": "15.46",
    "min2": "23.89", "max2": "79.75", "min3": "21.98", "max3": "76.95",
    "md": "2.19", "sd": "0.58", "dmin": "1.64", "dmax": "4.03",
    "rd": "-0.108", "count": "24",
}
UNREPRODUCIBLE = ("m2", "m3", "s2", "s3")
# Strings that must appear in the historical README when it can be read.
HISTORICAL_TEXT = ["θ₃ = 1.004 × θ₂ − 2.372", "R² = 0.999", "| Mean      | 47.03°      | 44.84°      | 2.19°",
                   "| SD        | 15.49°      | 15.46°      | 0.58°", "*r* = −0.108"]

OPTIONAL_TAGS = ("paper2_integrity", "paper2_angles", "paper2_statistics", "paper1_integrity",
                 "paper1_statistics", "precision_comparison", "kodak_placement", "draft_r2_unrounded",
                 "docs_optional")


# ---------------------------------------------------------------------------
class Report:
    def __init__(self):
        self.counts, self.failures, self.notes = {}, [], []

    def fail(self, check, msg):
        self.failures.append(f"[{check}] {msg}")

    def ok(self, check):
        self.counts[check] = self.counts.get(check, 0) + 1

    def result(self, check, passed, msg):
        if passed:
            self.ok(check)
        else:
            self.fail(check, msg)
        return passed


def fmt(x, dp):
    s = f"{x:.{dp}f}"
    return "0." + "0" * dp if s.lstrip("-") == "0." + "0" * dp else s


def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def mean(x):
    return sum(x) / len(x)


def sd(x):
    m = mean(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def pearson(x, y):
    mx, my = mean(x), mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def unit(v):
    n = math.sqrt(dot(v, v))
    return [x / n for x in v]


def acute(a, b):
    c = min(1.0, abs(dot(unit(a), unit(b))))
    return math.degrees(math.acos(c))


def directed(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, dot(unit(a), unit(b))))))


def statistics(t2, t3):
    d = [a - b for a, b in zip(t2, t3)]
    m2, m3 = mean(t2), mean(t3)
    sxx = sum((x - m2) ** 2 for x in t2)
    sxy = sum((x - m2) * (y - m3) for x, y in zip(t2, t3))
    r = pearson(t2, t3)
    slope = sxy / sxx
    return {"slope": slope, "intercept": m3 - slope * m2, "r": r, "r2": r * r,
            "m2": m2, "m3": m3, "s2": sd(t2), "s3": sd(t3),
            "min2": min(t2), "max2": max(t2), "min3": min(t3), "max3": max(t3),
            "md": mean(d), "sd": sd(d), "dmin": min(d), "dmax": max(d),
            "rd": pearson(t2, d), "vif": 1 / (1 - r * r), "count": sum(a > b for a, b in zip(t2, t3))}


def sensitivity(t2, t3):
    """First-order tolerance of each statistic to ±H rounding of the 48 angles."""
    base = statistics(t2, t3)
    tol = {k: 0.0 for k in base}
    eps = 1e-6
    for which in (0, 1):
        for i in range(N):
            a, b = list(t2), list(t3)
            (a if which == 0 else b)[i] += eps
            s = statistics(a, b)
            for k in ("slope", "intercept", "r", "r2", "m2", "m3", "s2", "s3", "md", "sd", "rd", "vif"):
                tol[k] += abs((s[k] - base[k]) / eps) * H
    for k in tol:
        tol[k] *= 1.05
    for k in ("min2", "max2", "min3", "max3"):
        tol[k] = H
    tol["dmin"] = tol["dmax"] = 2 * H
    tol["count"] = 0
    return tol


def r_squared(X, y):
    """R² of an OLS fit with intercept, by Householder QR."""
    n, k = len(y), len(X[0]) + 1
    A = [[1.0] + list(row) for row in X]
    b = list(y)
    for j in range(k):
        norm = math.sqrt(sum(A[i][j] ** 2 for i in range(j, n)))
        alpha = -norm if A[j][j] > 0 else norm
        v = [0.0] * n
        v[j] = A[j][j] - alpha
        for i in range(j + 1, n):
            v[i] = A[i][j]
        vv = sum(x * x for x in v)
        if vv == 0:
            continue
        for c in range(j, k):
            f = 2 * sum(v[i] * A[i][c] for i in range(j, n)) / vv
            for i in range(j, n):
                A[i][c] -= f * v[i]
        f = 2 * sum(v[i] * b[i] for i in range(j, n)) / vv
        for i in range(j, n):
            b[i] -= f * v[i]
    coef = [0.0] * k
    for j in range(k - 1, -1, -1):
        coef[j] = (b[j] - sum(A[j][c] * coef[c] for c in range(j + 1, k))) / A[j][j]
    fitted = [coef[0] + sum(c * x for c, x in zip(coef[1:], row)) for row in X]
    my = mean(y)
    return 1 - sum((a - f) ** 2 for a, f in zip(y, fitted)) / sum((a - my) ** 2 for a in y)


def betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        for aa in (m * (b - m) * x / ((qam + m2) * (a + m2)), -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))):
            d = 1 + aa * d
            d = 1 / (d if abs(d) > 1e-300 else 1e-300)
            c = 1 + aa / c
            c = c if abs(c) > 1e-300 else 1e-300
            h *= d * c
        if abs(d * c - 1) < 1e-15:
            break
    return h


def betai(a, b, x):
    if x <= 0 or x >= 1:
        return 0.0 if x <= 0 else 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lb) * betacf(a, b, x) / a
    return 1 - math.exp(lb) * betacf(b, a, 1 - x) / b


def p_r(r, n):
    """Two-sided p-value of a Pearson correlation (t-test, n − 2 df)."""
    df = n - 2
    t2 = r * r * df / (1 - r * r)
    return betai(df / 2, 0.5, df / (df + t2))


def reproduces_historical(t2, t3):
    """True if (t2, t3) reproduce all four historical means and SDs at 2 dp."""
    return (fmt(mean(t2), 2), fmt(mean(t3), 2), fmt(sd(t2), 2), fmt(sd(t3), 2)) == \
        tuple(HISTORICAL[k] for k in UNREPRODUCIBLE)


# ---------------------------------------------------------------------------
def git_blob(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def read_provenance(path, spec, tag, rep):
    """Parse a provenance manifest: exact header and 24 well-formed entries."""
    if not path.is_file():
        rep.fail(tag, f"{path.name} not found")
        return None
    lines = path.read_text().splitlines()
    header = [l for l in lines if l.startswith("#")]
    for key in ("source", "commit", "path"):
        want = f"# {key}: {spec[key]}"
        rep.result(tag, want in header, f"{path.name}: header line '{want}' missing or altered")
    names = {f"{i}{spec['suffix']}" for i in IDS}
    entries, ok = {}, True
    for l in lines:
        if l.startswith("#"):
            continue
        m = re.fullmatch(r"([0-9a-f]{64})  ([0-9a-f]{40})  (\S+)", l)
        if not m:
            ok = rep.result(tag, False, f"{path.name}: malformed entry {l!r}")
            continue
        sha, blob, name = m.groups()
        if name in entries:
            ok = rep.result(tag, False, f"{path.name}: duplicate entry {name}")
        elif name not in names:
            ok = rep.result(tag, False, f"{path.name}: unexpected entry {name}")
        entries[name] = (sha, blob)
    missing = sorted(names - set(entries))
    rep.result(tag, not missing, f"{path.name}: entries missing for {missing}")
    if ok and not missing:
        rep.ok(tag)
    return entries


def check_files(folder, entries, spec, tag, rep, strict_population=True):
    """Hash-check the 24 files in a folder. Returns {image: bytes}."""
    data = {}
    names = {f"{i}{spec['suffix']}" for i in IDS}
    if strict_population:
        present = {p.name for p in folder.iterdir()} if folder.is_dir() else set()
        extra, missing = sorted(present - names), sorted(names - present)
        rep.result("population", not extra and not missing,
                   f"{folder.name}: missing {missing}, unexpected {extra}")
    for i in IDS:
        name = f"{i}{spec['suffix']}"
        p = folder / name
        if not p.is_file():
            if not strict_population:
                rep.fail(tag, f"{name} not found in {folder}")
            continue
        b = p.read_bytes()
        if entries is not None and name in entries:
            sha, blob = entries[name]
            if rep.result(tag, hashlib.sha256(b).hexdigest() == sha and git_blob(b) == blob,
                          f"{name}: SHA-256 or Git blob ID differs from the manifest"):
                data[i] = b
    return data


def check_historical(manifest, rep):
    if not manifest.is_file():
        rep.fail("manifest", "scripts/historical_manifest.sha256 not found")
        return
    lines = manifest.read_text().splitlines()
    rep.result("manifest", f"# commit: {BASE_COMMIT}" in lines, "historical manifest commit line missing or altered")
    want = {"baetzel_2026_orthogonal_constraint.pdf": "unchanged", "README.md": "revised"}
    seen = {}
    for l in lines:
        if l.startswith("#"):
            continue
        m = re.fullmatch(r"([0-9a-f]{64})  ([0-9a-f]{40})  (unchanged|revised)  (\S+)", l)
        if not m:
            rep.fail("manifest", f"malformed historical manifest entry {l!r}")
            continue
        sha, blob, mode, path = m.groups()
        if path in seen or want.get(path) != mode:
            rep.fail("manifest", f"unexpected or duplicate historical manifest entry {path} ({mode})")
            continue
        seen[path] = (sha, blob)
    rep.result("manifest", set(seen) == set(want), f"historical manifest entries {sorted(seen)} vs {sorted(want)}")

    if "baetzel_2026_orthogonal_constraint.pdf" in seen:
        sha, blob = seen["baetzel_2026_orthogonal_constraint.pdf"]
        p = REPO / "baetzel_2026_orthogonal_constraint.pdf"
        b = p.read_bytes() if p.is_file() else b""
        rep.result("integrity", hashlib.sha256(b).hexdigest() == sha and git_blob(b) == blob,
                   "baetzel_2026_orthogonal_constraint.pdf differs from the historical file")

    if "README.md" in seen:
        sha, blob = seen["README.md"]
        if not (REPO / ".git").exists():
            rep.notes.append("historical README: not checked (not a Git clone); its hash is recorded in "
                             "scripts/historical_manifest.sha256")
            return

        def git(*args):
            return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True)

        tree = git("rev-parse", "--verify", "-q", f"{BASE_COMMIT}:README.md")
        if tree.returncode == 0:
            rep.result("historical_readme", tree.stdout.decode().strip() == blob,
                       f"README.md at {BASE_COMMIT[:7]} has a different blob ID from the manifest")
        obj = git("cat-file", "blob", blob)
        if obj.returncode != 0:
            rep.notes.append("historical README: not checked (Git object not present in this clone; "
                             "fetch more history to check it)")
            return
        content = obj.stdout
        rep.result("historical_readme", hashlib.sha256(content).hexdigest() == sha,
                   "historical README content does not match the manifest SHA-256")
        text = content.decode("utf-8", "replace")
        for s in HISTORICAL_TEXT:
            rep.result("historical_readme", s in text, f"historical README does not contain {s!r}")
        rep.notes.append(f"historical README verified against Git object {blob[:12]}"
                         + (f" at commit {BASE_COMMIT[:7]}" if tree.returncode == 0 else ""))


def load_paper3(data, rep):
    t1, t2, t3, eff = [], [], [], []
    for i in IDS:
        if i not in data:
            return None
        try:
            d = json.loads(data[i])
        except ValueError as e:
            rep.fail("schema", f"{i}: {e}")
            return None
        if not rep.result("identity", d.get("image_id") == i, f"{i}: image_id is {d.get('image_id')!r}"):
            return None
        a = d.get("angular_misalignment")
        vals = [a.get(k) if isinstance(a, dict) else None
                for k in ("theta_1_PC1_Y", "theta_2_PC2_Cb", "theta_3_PC3_Cr")]
        e = d.get("decorrelation_efficiency_pct")
        good = all(is_num(v) and 0 <= v <= 90 and abs(v * 100 - round(v * 100)) < 1e-6 for v in vals) \
            and is_num(e) and abs(e * 10 - round(e * 10)) < 1e-6
        if not rep.result("schema", good, f"{i}: angles must be finite, in [0°, 90°] and stored at 2 dp; "
                                          f"efficiency at 1 dp"):
            return None
        t1.append(vals[0]); t2.append(vals[1]); t3.append(vals[2]); eff.append(e)
    return t1, t2, t3, eff


def eigvecs(i, b, source, rep, tag):
    d = json.loads(b)
    try:
        if source == "paper2":
            V = d["pca_decomposition"]["eigenvectors"]
            V = [[float(x) for x in row] for row in V]
        else:
            E = d["eigendecomposition"]
            V = [[float(E[k]["eigenvector"][c]) for c in "RGB"] for k in ("PC1", "PC2", "PC3")]
    except (KeyError, TypeError, ValueError) as e:
        rep.fail(tag, f"{i}: eigenvectors unreadable ({e})")
        return None
    tol = 1e-5 if source == "paper2" else 3e-4
    if not rep.result(tag, all(abs(math.sqrt(dot(v, v)) - 1) < tol for v in V), f"{i}: eigenvectors not unit-norm"):
        return None
    return V


# ---------------------------------------------------------------------------
def geometry(rep):
    Y, Cb, Cr = [unit(r) for r in BT601]
    g = {"yb": directed(BT601[0], BT601[1]), "yr": directed(BT601[0], BT601[2]),
         "cbcr": directed(BT601[1], BT601[2])}
    g["delta"] = 90 - g["cbcr"]
    n = unit(cross(Cb, Cr))
    u, v = Cb, cross(n, Cb)
    g["nY"] = acute(n, Y)
    g["n"], g["u"], g["v"] = n, u, v

    # Restricted case: PC1 = n; PC2 = cos φ u + sin φ v; PC3 = n × PC2.
    delta = g["delta"]
    grid = [x / 4 for x in range(-360, 361)] + [-delta, 90 - delta, -delta / 2, 90 - delta / 2]
    worst, branch_ok, band_ok = 0.0, True, True
    for phi in grid:
        r = math.radians(phi)
        p2 = [math.cos(r) * a + math.sin(r) * b for a, b in zip(u, v)]
        p3 = cross(n, p2)
        th2, th3 = acute(p2, Cb), acute(p3, Cr)
        f2 = math.degrees(math.acos(min(1.0, abs(math.cos(r)))))
        f3 = math.degrees(math.acos(min(1.0, abs(math.cos(math.radians(phi + delta))))))
        worst = max(worst, abs(th2 - f2), abs(th3 - f3), abs(acute(n, Y) - g["nY"]))
        if -90 <= phi <= -delta:
            branch_ok &= abs((th2 - th3) - delta) < 1e-6
        elif 0 <= phi <= 90 - delta:
            branch_ok &= abs((th2 - th3) + delta) < 1e-6
        elif phi in (-delta / 2, 90 - delta / 2):
            band_ok &= abs(abs(th2 - th3) - delta) > 0.5 * delta
    rep.result("geometry", worst < 1e-6, f"restricted-case formulas differ from vector angles by {worst:.2e}°")
    rep.result("geometry", branch_ok, "restricted case: θ₂ − θ₃ is not ±δ on its branches")
    rep.result("geometry", band_ok, "restricted case: the folding bands do not depart from ±δ")

    # Counterexample: PC2 = Cb; PC3 = normalized projection of Cr ⟂ PC2; PC1 = PC2 × PC3.
    p2 = Cb
    p3 = unit([c - dot(Cr, p2) * x for c, x in zip(Cr, p2)])
    p1 = cross(p2, p3)
    ortho = max(abs(dot(p1, p2)), abs(dot(p1, p3)), abs(dot(p2, p3)),
                *(abs(math.sqrt(dot(w, w)) - 1) for w in (p1, p2, p3)))
    rep.result("geometry", ortho < 1e-12, f"counterexample basis not orthonormal ({ortho:.1e})")
    g["cx"] = [acute(p1, Y), acute(p2, Cb), acute(p3, Cr)]
    rep.result("geometry", g["cx"][1] < g["cx"][2], "counterexample does not have θ₂ < θ₃")

    # Rotation about PC2 = Cb by ψ: θ₂ stays 0°, θ₃ rises continuously from δ to 90°.
    th3s, prev, mono = [], -1.0, True
    for k in range(0, 361):
        r = math.radians(k / 4)
        q3 = [math.cos(r) * a + math.sin(r) * b for a, b in zip(p3, p1)]
        t = acute(q3, Cr)
        mono &= t >= prev - 1e-12
        prev = t
        th3s.append(t)
    q1 = [-x for x in p3]  # ψ = 90°
    g["psi90"] = [acute(q1, Y), acute(p2, Cb), acute(p1, Cr)]
    rep.result("geometry", mono and abs(th3s[0] - delta) < 1e-9 and abs(th3s[-1] - 90) < 1e-9,
               "rotation about PC2: θ₃ is not continuous and monotone from δ to 90°")
    return g


def placement(V, g):
    n, u, v = g["n"], g["u"], g["v"]
    pc1, pc2 = V[0], unit(V[1])
    p = [a - dot(pc2, n) * b for a, b in zip(pc2, n)]
    if dot(p, u) < 0:
        p = [-x for x in p]
    return acute(pc1, n), math.degrees(math.atan2(dot(p, v), dot(p, u)))


# ---------------------------------------------------------------------------
def md_table(text, *tokens):
    lines = text.splitlines()
    for k, l in enumerate(lines):
        if l.startswith("|") and all(t in l for t in tokens):
            rows = []
            for m in lines[k + 2:]:
                if not m.startswith("|"):
                    break
                rows.append([c.strip() for c in m.strip().strip("|").split("|")])
            return rows
    return None


def tokens(cell):
    return re.findall(r"-?\d+(?:\.\d+)?", cell.replace("−", "-"))


def check_docs(readme, corrections, s, g, opt, rep):
    t_opt = "docs_optional"

    def cell_ok(tag, where, cell, expected):
        got = tokens(cell)
        rep.result(tag, got == expected,
                   f"{where}: {cell!r}, expected {expected}")

    # CORRECTIONS.md: precision-convention table.
    rows = md_table(corrections, "Statistic", "Paper III archived angles", "Paper II", "Paper I", "Historical README")
    if rows is None:
        rep.fail("docs", "CORRECTIONS.md precision-convention table not found")
    else:
        by = {r[0]: r for r in rows}
        rep.result("docs", [r[0] for r in rows] == [lab for _, lab, _ in STATS],
                   f"CORRECTIONS.md precision-convention rows {[r[0] for r in rows]}")
        for key, lab, dp in STATS:
            r = by.get(lab)
            if r is None or len(r) != 5:
                rep.fail("docs", f"CORRECTIONS.md precision-convention row {lab!r} missing or malformed")
                continue
            for col, conv, tag in ((1, s, "docs"), (2, opt.get("paper2"), t_opt), (3, opt.get("paper1"), t_opt)):
                if conv is None:
                    continue
                want = [str(conv["count"]), "24"] if dp is None else [fmt(conv[key], dp)]
                cell_ok(tag, f"CORRECTIONS.md {lab} column {col}", r[col], want)
            hist = HISTORICAL.get(key)
            want = [] if hist is None else ([hist, "24"] if key == "count" else [hist])
            got = tokens(r[4])
            rep.result("docs", got == want, f"CORRECTIONS.md {lab} historical value {r[4]!r}, expected {want}")
        for col, name in ((2, "paper2"), (3, "paper1")):
            if opt.get(name) is None:
                rep.notes.append(f"CORRECTIONS.md precision-convention column {col + 1}: not checked "
                                 f"(requires --{name}-dir)")

    # CORRECTIONS.md: reference geometry.
    rows = md_table(corrections, "Reference quantity", "Value")
    spec = [("Y–Cb angle (directed rows)", [(g["yb"], 4)]),
            ("Y–Cr angle (directed rows)", [(g["yr"], 4)]),
            ("Cb–Cr angle", [(g["cbcr"], 4)]),
            ("δ = 90° − Cb–Cr angle", [(g["delta"], 6)]),
            ("Normal n ↔ Y (acute)", [(g["nY"], 4)]),
            ("Counterexample θ₁, θ₂, θ₃", [(x, 4) for x in g["cx"]]),
            ("Rotation about PC2, ψ = 90°: θ₁, θ₂, θ₃", [(x, 2) for x in g["psi90"]])]
    if rows is None:
        rep.fail("docs", "CORRECTIONS.md reference-geometry table not found")
    else:
        by = {r[0]: r for r in rows}
        rep.result("docs", [r[0] for r in rows] == [lab for lab, _ in spec],
                   f"CORRECTIONS.md reference-geometry rows {[r[0] for r in rows]}")
        for lab, vals in spec:
            if lab in by and len(by[lab]) == 2:
                cell_ok("docs", f"CORRECTIONS.md {lab}", by[lab][1], [fmt(x, d) for x, d in vals])
            else:
                rep.fail("docs", f"CORRECTIONS.md reference-geometry row {lab!r} missing")

    # CORRECTIONS.md: Kodak placement (optional).
    rows = md_table(corrections, "Kodak placement", "Value")
    if rows is None:
        rep.fail("docs", "CORRECTIONS.md Kodak placement table not found")
    elif opt.get("placement") is None:
        rep.notes.append("CORRECTIONS.md Kodak placement table: not checked (requires --paper2-dir)")
    else:
        pl = opt["placement"]
        spec = [("PC1 ↔ n, range", [fmt(pl["tmin"], 2), fmt(pl["tmax"], 2)]),
                ("PC1 ↔ n, mean", [fmt(pl["tmean"], 2)]),
                ("Signed φ, range", [fmt(pl["pmin"], 2), fmt(pl["pmax"], 2)]),
                ("Images on the branch φ ∈ [−90°, −δ]", [str(pl["onbranch"]), "24"]),
                ("Smallest distance from a branch boundary", [fmt(pl["dist"], 2)])]
        by = {r[0]: r for r in rows}
        rep.result(t_opt, [r[0] for r in rows] == [lab for lab, _ in spec],
                   f"CORRECTIONS.md Kodak placement rows {[r[0] for r in rows]}")
        for lab, want in spec:
            if lab in by and len(by[lab]) == 2:
                got = tokens(by[lab][1])
                rep.result(t_opt, got == want, f"CORRECTIONS.md {lab}: {by[lab][1]!r}, expected {want}")
            else:
                rep.fail(t_opt, f"CORRECTIONS.md Kodak placement row {lab!r} missing")

    # CORRECTIONS.md: draft R² statements.
    rep.result("docs", f"R² = {fmt(s['draft_r2'], 6)}" in corrections,
               f"CORRECTIONS.md does not state the 2-dp draft refit R² = {fmt(s['draft_r2'], 6)}")
    if opt.get("draft_r2") is not None:
        rep.result(t_opt, f"R² = {fmt(opt['draft_r2'], 6)}" in corrections,
                   f"CORRECTIONS.md does not state the unrounded R² = {fmt(opt['draft_r2'], 6)}")

    for name, text in (("README.md", readme), ("CORRECTIONS.md", corrections)):
        want = f"r = {fmt(s['rd'], 3)}, p = {fmt(s['p_rd'], 2)}"
        if name == "CORRECTIONS.md":
            want = f"r = {fmt(s['rd'], 3)} (p = {fmt(s['p_rd'], 2)})"
        rep.result("docs", want.replace("-", "−") in text, f"{name} does not state {want!r}")
    if opt.get("paper1_rounding") is not None:
        want = f"in {opt['paper1_rounding']} of 48 cases"
        rep.result(t_opt, want in corrections, f"CORRECTIONS.md does not state the Paper I rounding count {want!r}")

    # README.md: regression statement and descriptive table (2 dp).
    line = (f"θ₃ = {fmt(s['slope'], 6)} θ₂ − {fmt(-s['intercept'], 6)} "
            f"(r = {fmt(s['r'], 6)}, R² = {fmt(s['r2'], 6)}, n = 24)")
    rep.result("docs", line in readme, f"README.md does not contain the regression statement {line!r}")
    rows = md_table(readme, "Statistic", "θ₂ (PC2↔Cb)", "θ₃ (PC3↔Cr)", "θ₂ − θ₃")
    spec = [("Mean", ("m2", "m3", "md")), ("SD (sample)", ("s2", "s3", "sd")),
            ("Minimum", ("min2", "min3", "dmin")), ("Maximum", ("max2", "max3", "dmax"))]
    if rows is None:
        rep.fail("docs", "README.md descriptive table not found")
    else:
        by = {r[0]: r for r in rows}
        rep.result("docs", [r[0] for r in rows] == [lab for lab, _ in spec],
                   f"README.md descriptive rows {[r[0] for r in rows]}")
        for lab, keys in spec:
            if lab in by and len(by[lab]) == 4:
                for c, k in enumerate(keys, 1):
                    cell_ok("docs", f"README.md {lab} column {c}", by[lab][c], [fmt(s[k], 2)])
            else:
                rep.fail("docs", f"README.md descriptive row {lab!r} missing")
    acute_rows = [fmt(180 - g["yb"], 2), fmt(180 - g["yr"], 2), fmt(g["cbcr"], 2)]
    for text in (f"δ = {fmt(g['delta'], 6)}°", f"{fmt(s['vif'], 1)}",
                 f"{fmt(g['yb'], 2)}° (Y–Cb), {fmt(g['yr'], 2)}° (Y–Cr) and {fmt(g['cbcr'], 2)}° (Cb–Cr)",
                 f"acute axis angles they are {acute_rows[0]}°, {acute_rows[1]}° and {acute_rows[2]}°"):
        rep.result("docs", text in readme, f"README.md does not contain {text!r}")
    if opt.get("placement") is not None:
        pl = opt["placement"]
        text = f"{fmt(pl['tmin'], 2)}°–{fmt(pl['tmax'], 2)}°"
        rep.result(t_opt, text in readme, f"README.md does not contain the PC1–n range {text!r}")


# ---------------------------------------------------------------------------
def prepare_output(out, protected):
    out = out.resolve()
    for p in protected:
        if out == p or p in out.parents:
            sys.exit(f"ERROR: output folder must be outside {p}")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        sys.exit(f"ERROR: output folder {out} exists and is not empty; choose a new folder")
    out.mkdir(parents=True, exist_ok=True)
    return out


def optional_dir(arg, sub):
    if arg is None:
        return None
    p = Path(arg).resolve()
    return p / sub if (p / sub).is_dir() else p


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--paper2-dir", default=None, help="Paper II checkout or folder holding its 24 records")
    ap.add_argument("--paper1-dir", default=None, help="Paper I checkout or folder holding its 24 baseline records")
    ap.add_argument("--output", default=None,
                    help="new or empty folder for the report (default: verification_output/run-<UTC timestamp>)")
    a = ap.parse_args()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out_dir = prepare_output(Path(a.output) if a.output else REPO / "verification_output" / f"run-{stamp}",
                             [(REPO / "upstream").resolve()])
    rep = Report()

    # Core: integrity.
    check_historical(REPO / "scripts" / "historical_manifest.sha256", rep)
    spec3 = UPSTREAM["paper3"]
    entries = read_provenance(REPO / spec3["manifest"], spec3, "upstream_manifest", rep)
    data = check_files(REPO / PAPER3_DIR, entries, spec3, "upstream_integrity", rep)
    loaded = load_paper3(data, rep) if len(data) == N else None
    if len(data) != N:
        rep.fail("statistics", "statistics not computed: Paper III records incomplete")

    g = geometry(rep)
    s, tol, opt = None, None, {}
    if loaded is not None:
        t1, t2, t3, eff = loaded
        s = statistics(t2, t3)
        tol = sensitivity(t2, t3)
        s["draft_r2"] = r_squared(list(zip(t1, t2, t3)), eff)
        for key, lab, dp in STATS:
            got = str(s[key]) if dp is None else fmt(s[key], dp)
            rep.result("statistics", got == CANONICAL[key], f"{lab}: {got} vs declared {CANONICAL[key]}")
        rep.result("ordering", s["count"] == N, f"θ₂ > θ₃ in {s['count']} of 24 images")
        rep.result("draft_r2", fmt(s["draft_r2"], 3) == "0.578",
                   f"2-dp refit R² {s['draft_r2']:.6f} does not round to the draft's 0.578")
        # Historical values.
        for key, pub in HISTORICAL.items():
            dp = len(pub.split(".")[1]) if "." in pub else 0
            got = str(s[key]) if key == "count" else fmt(s[key], dp)
            if key in UNREPRODUCIBLE:
                rep.result("historical_values", got != pub, f"{key}: historical {pub} is reproduced ({got})")
            else:
                rep.result("historical_values", got == pub, f"{key}: historical {pub} vs canonical {got}")
        import itertools
        pop = (fmt(mean(t2), 2), fmt(mean(t3), 2), fmt(sd(t2) * math.sqrt(23 / 24), 2), fmt(sd(t3) * math.sqrt(23 / 24), 2))
        rep.result("historical_values", pop != tuple(HISTORICAL[k] for k in UNREPRODUCIBLE),
                   "population SDs reproduce the historical values")
        hits = [drop for k in (1, 2, 3) for drop in itertools.combinations(range(N), k)
                if reproduces_historical([x for j, x in enumerate(t2) if j not in drop],
                                         [x for j, x in enumerate(t3) if j not in drop])]
        rep.result("historical_values", not hits, f"removing images {hits[:3]} reproduces the historical values")
        s["p_rd"] = p_r(s["rd"], N)
        ratio = s["slope"] / s["r"]
        rep.result("historical_values", ratio > 1 and float(HISTORICAL["s3"]) < float(HISTORICAL["s2"]),
                   "historical SD ordering is not inconsistent with the published slope and r")
        rep.notes.append(f"slope / r = {ratio:.4f} requires SD(θ₃) > SD(θ₂); historical README reports "
                         f"{HISTORICAL['s2']}° > {HISTORICAL['s3']}°")
        rep.notes.append("propagated ±0.005° rounding sensitivity (characterization only): " + ", ".join(
            f"{k} {tol[k]:.2e}" for k in ("slope", "intercept", "r", "m2", "s2", "md", "sd", "rd", "vif")))

    # Optional: Paper II.
    if a.paper2_dir:
        spec = UPSTREAM["paper2"]
        ent = read_provenance(REPO / spec["manifest"], spec, "paper2_integrity", rep)
        d2 = check_files(optional_dir(a.paper2_dir, "PDF and JSON"), ent, spec, "paper2_integrity", rep,
                         strict_population=False)
        if len(d2) == N and loaded is not None:
            V = {i: eigvecs(i, d2[i], "paper2", rep, "paper2_angles") for i in IDS}
            if all(V.values()):
                Y, Cb, Cr = BT601
                u2 = [acute(V[i][1], Cb) for i in IDS]
                u3 = [acute(V[i][2], Cr) for i in IDS]
                u1 = [acute(V[i][0], Y) for i in IDS]
                same = sum(round(x, 2) == y for x, y in zip(u2 + u3, t2 + t3))
                rep.result("paper2_angles", same == 2 * N,
                           f"{same} of 48 archived angles equal the unrounded angles rounded to 2 dp")
                p2 = statistics(u2, u3)
                opt["paper2"] = p2
                ab = [[0.299, 0.587, 0.114], [-0.169, -0.331, 0.5], [0.5, -0.419, -0.081]]
                rep.result("paper2_statistics", not reproduces_historical([acute(V[i][1], ab[1]) for i in IDS],
                                                                       [acute(V[i][2], ab[2]) for i in IDS]),
                           "abbreviated coefficients reproduce the historical values")
                rep.result("paper2_statistics", not reproduces_historical(u2, u3),
                           "unrounded angles reproduce the historical values")
                rep.result("paper2_statistics", p2["count"] == N, f"unrounded ordering {p2['count']} of 24")
                for key, lab, _ in STATS:
                    rep.result("precision_comparison", abs(p2[key] - s[key]) <= tol[key],
                               f"{lab}: unrounded {p2[key]:.8f} differs from canonical {s[key]:.8f} "
                               f"by more than {tol[key]:.2e}")
                opt["draft_r2"] = r_squared(list(zip(u1, u2, u3)), eff)
                rep.result("draft_r2_unrounded", fmt(opt["draft_r2"], 3) == "0.576",
                           f"unrounded R² {opt['draft_r2']:.6f} does not round to Paper III's 0.576")
                pl = [placement(V[i], g) for i in IDS]
                tl, ph = [x for x, _ in pl], [y for _, y in pl]
                on = sum(-90 <= y <= -g["delta"] for y in ph)
                dist = min(min(y + 90, -g["delta"] - y) for y in ph)
                opt["placement"] = {"tmin": min(tl), "tmax": max(tl), "tmean": mean(tl),
                                    "pmin": min(ph), "pmax": max(ph), "onbranch": on, "dist": dist}
                rep.result("kodak_placement", on == N, f"{on} of 24 images on the branch φ ∈ [−90°, −δ]")
                flipped = [placement([[-x for x in V[i][0]], [-x for x in V[i][1]], V[i][2]], g) for i in IDS]
                rep.result("kodak_placement", all(abs(f[0] - p[0]) < 1e-9 and abs(f[1] - p[1]) < 1e-9
                                                  for f, p in zip(flipped, pl)),
                           "placement depends on eigenvector signs")
    else:
        rep.notes.append("optional Paper II comparison: not run (use --paper2-dir)")

    # Optional: Paper I.
    if a.paper1_dir:
        spec = UPSTREAM["paper1"]
        ent = read_provenance(REPO / spec["manifest"], spec, "paper1_integrity", rep)
        d1 = check_files(optional_dir(a.paper1_dir, "baseline"), ent, spec, "paper1_integrity", rep,
                         strict_population=False)
        if len(d1) == N:
            V = {i: eigvecs(i, d1[i], "paper1", rep, "paper1_statistics") for i in IDS}
            if all(V.values()):
                a2, a3 = [acute(V[i][1], BT601[1]) for i in IDS], [acute(V[i][2], BT601[2]) for i in IDS]
                p1 = statistics(a2, a3)
                opt["paper1"] = p1
                if loaded is not None:
                    same = sum(round(x, 2) == y for x, y in zip(a2 + a3, t2 + t3))
                    opt["paper1_rounding"] = same
                    rep.result("paper1_statistics", same < 2 * N, "Paper I angles round to all 48 archived values")
                rep.result("paper1_statistics", not reproduces_historical(a2, a3),
                           "Paper I angles reproduce the historical values")
                rep.result("paper1_statistics", fmt(p1["intercept"], 3) == "-2.369",
                           f"Paper I intercept {p1['intercept']:.6f}")
    else:
        rep.notes.append("optional Paper I comparison: not run (use --paper1-dir)")

    # Documentation.
    docs = {}
    for name in ("README.md", "CORRECTIONS.md"):
        p = REPO / name
        if p.is_file():
            docs[name] = p.read_text(encoding="utf-8")
        else:
            rep.fail("docs", f"{name} not found")
    if s is None:
        rep.fail("docs", "documentation not checked: statistics unavailable")
    elif len(docs) == 2:
        check_docs(docs["README.md"], docs["CORRECTIONS.md"], s, g, opt, rep)

    status = "PASS" if not rep.failures else "FAIL"
    core = {k: v for k, v in rep.counts.items() if k not in OPTIONAL_TAGS}
    optional = {k: v for k, v in rep.counts.items() if k in OPTIONAL_TAGS}
    lines = [
        "Orthogonal Constraint (Paper III-N) verification",
        f"Status: {status}",
        "Scope: archived Paper III angle records, reference geometry, historical file integrity and "
        "documentation. Not a pixel-level reproduction.",
        "",
        "Core checks passed (offline):", *[f"  {k}: {v}" for k, v in sorted(core.items())],
        "",
        "Optional comparisons passed:", *([f"  {k}: {v}" for k, v in sorted(optional.items())] or ["  none run"]),
        "",
        "Notes:", *([f"  {n}" for n in rep.notes] or ["  none"]),
        "",
        f"Failures ({len(rep.failures)}):", *([f"  {f}" for f in rep.failures] or ["  none"]),
    ]
    text = "\n".join(lines) + "\n"
    values = None
    if s is not None:
        values = {"canonical": {k: s[k] for k, _, _ in STATS} | {"draft_r2": s["draft_r2"]},
                  "sensitivity": tol,
                  "geometry": {k: g[k] for k in ("yb", "yr", "cbcr", "delta", "nY", "cx", "psi90")},
                  **{k: (dict(v) if isinstance(v, dict) else v) for k, v in opt.items()}}
    (out_dir / "report.txt").write_text(text)
    (out_dir / "report.json").write_text(json.dumps({
        "status": status, "core_checks_passed": core, "optional_checks_passed": optional,
        "notes": rep.notes, "failures": rep.failures, "values": values}, indent=2, ensure_ascii=False) + "\n")
    print(text, end="")
    print(f"Report written to {out_dir}")
    sys.exit(0 if status == "PASS" else 1)


if __name__ == "__main__":
    main()
