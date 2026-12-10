#!/usr/bin/env python3
"""
Failure-case tests for scripts/verify_records.py.

Each case copies the repository to a temporary folder, applies one
deliberate defect and requires the verifier to exit with status 1 and
report the expected check. The canonical copy must pass. The
repository's own files are never modified.

With --paper2-dir and --paper1-dir, the optional comparisons are also
run on the canonical copy, and failure cases for those inputs are
added (using temporary copies of the supplied files).

Usage: python3 scripts/test_verify_records.py [--paper2-dir DIR] [--paper1-dir DIR]
"""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
UP = "upstream/paper3-19ab5ea"
UP_MANIFEST = "upstream/paper3-19ab5ea.sha256"
MANIFEST = "scripts/historical_manifest.sha256"
PDF = "baetzel_2026_orthogonal_constraint.pdf"
COPY = ["upstream", "scripts", PDF, "README.md", "CORRECTIONS.md"]


def edit_text(rel, old, new):
    def apply(root):
        p = root / rel
        text = p.read_text(encoding="utf-8")
        assert text.count(old) == 1, f"test fixture not found once in {rel}: {old!r}"
        p.write_text(text.replace(old, new), encoding="utf-8")
    return apply


def lines_of(rel, fn):
    def apply(root):
        p = root / rel
        p.write_text("\n".join(fn(p.read_text().splitlines())) + "\n")
    return apply


def flip_byte(rel):
    def apply(root):
        p = root / rel
        b = bytearray(p.read_bytes())
        b[len(b) // 2] ^= 0x01
        p.write_bytes(bytes(b))
    return apply


def rehashed(image, fn):
    """Edit a Paper III record and update its manifest entry, so that only
    the content checks can detect the change."""
    name = f"{image}_geometry.json"

    def apply(root):
        p = root / UP / name
        d = json.loads(p.read_text())
        fn(d)
        p.write_text(json.dumps(d, indent=2))
        data = p.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        m = root / UP_MANIFEST
        m.write_text("\n".join(f"{sha}  {blob}  {name}" if l.endswith("  " + name) else l
                               for l in m.read_text().splitlines()) + "\n")
    return apply


def angle(key, value):
    return lambda d: d["angular_misalignment"].__setitem__(key, value)


def swap(d):
    a = d["angular_misalignment"]
    a["theta_2_PC2_Cb"], a["theta_3_PC3_Cr"] = a["theta_3_PC3_Cr"], a["theta_2_PC2_Cb"]


CASES = [
    # Paper III records: population, provenance and integrity
    ("record missing", lambda r: (r / UP / "kodim07_geometry.json").unlink(), "[population]"),
    ("unexpected file in record folder", lambda r: (r / UP / "notes.txt").write_text("x"), "[population]"),
    ("record byte changed", flip_byte(f"{UP}/kodim12_geometry.json"), "[upstream_integrity]"),
    ("provenance commit altered", edit_text(UP_MANIFEST, "# commit: 19ab5ea4669c", "# commit: c4f259c00000"), "[upstream_manifest]"),
    ("provenance source altered", edit_text(UP_MANIFEST, "geometry-of-misalignment", "geometry-of-alignment"), "[upstream_manifest]"),
    ("provenance entry missing", lines_of(UP_MANIFEST, lambda l: l[:-1]), "[upstream_manifest]"),
    ("provenance entry duplicated", lines_of(UP_MANIFEST, lambda l: l + [l[-1]]), "[upstream_manifest]"),
    ("provenance entry malformed", lines_of(UP_MANIFEST, lambda l: l[:6] + [l[6][:-3]] + l[7:]), "[upstream_manifest]"),
    # Record content, hashes updated
    ("θ₂ changed by 0.01°, hashes updated", rehashed("kodim18", angle("theta_2_PC2_Cb", 40.33)), "[statistics]"),
    ("θ₂ and θ₃ swapped, hashes updated", rehashed("kodim05", swap), "[ordering]"),
    ("angle stored at 3 dp, hashes updated", rehashed("kodim09", angle("theta_3_PC3_Cr", 29.931)), "[schema]"),
    ("angle outside [0°, 90°], hashes updated", rehashed("kodim10", angle("theta_2_PC2_Cb", 90.5)), "[schema]"),
    ("non-numeric angle, hashes updated", rehashed("kodim11", angle("theta_3_PC3_Cr", "64.45")), "[schema]"),
    ("image_id altered, hashes updated", rehashed("kodim04", lambda d: d.__setitem__("image_id", "kodim40")), "[identity]"),
    ("efficiency altered, hashes updated",
     rehashed("kodim22", lambda d: d.__setitem__("decorrelation_efficiency_pct", 72.3)), "[draft_r2]"),
    # Historical files
    ("historical PDF changed", flip_byte(PDF), "[integrity]"),
    ("historical manifest commit altered", edit_text(MANIFEST, "# commit: 4bb8bb9162", "# commit: 637f6acdee"), "[manifest]"),
    ("historical manifest entry missing", lines_of(MANIFEST, lambda l: l[:-1]), "[manifest]"),
    ("historical manifest PDF marked revised", edit_text(MANIFEST, "unchanged  baetzel", "revised  baetzel"), "[manifest]"),
    ("historical manifest entry malformed", lines_of(MANIFEST, lambda l: l[:-1] + [l[-1].replace("  ", " ", 1)]), "[manifest]"),
    # Documentation
    ("README table value", edit_text("README.md", "| Mean | 46.79° |", "| Mean | 47.03° |"), "[docs]"),
    ("README regression statement", edit_text("README.md", "θ₃ = 1.003984 θ₂ − 2.372236 (r", "θ₃ = 1.003941 θ₂ − 2.372236 (r"), "[docs]"),
    ("README cell with an extra number", edit_text("README.md", "| Mean | 46.79° |", "| Mean | 46.79° (47.03°) |"), "[docs]"),
    ("CORRECTIONS cell with an extra number", edit_text("CORRECTIONS.md", "| Slope | 1.003984 |", "| Slope | 1.003984 (1.004) |"), "[docs]"),
    ("README acute axis angles", edit_text("README.md", "they are 63.19°, 76.10°", "they are 63.19°, 76.01°"), "[docs]"),
    ("README row missing", edit_text("README.md", "| Maximum | 79.75° | 76.95° | 4.03° |\n", ""), "[docs]"),
    ("README p-value", edit_text("README.md", "(r = −0.108, p = 0.61)", "(r = −0.108, p = 0.16)"), "[docs]"),
    ("CORRECTIONS slope at reduced precision", edit_text("CORRECTIONS.md", "| Slope | 1.003984 |", "| Slope | 1.00398 |"), "[docs]"),
    ("CORRECTIONS canonical mean", edit_text("CORRECTIONS.md", "| Mean θ₂ | 46.78625° |", "| Mean θ₂ | 46.78558° |"), "[docs]"),
    ("CORRECTIONS historical value", edit_text("CORRECTIONS.md", "| 15.49° |", "| 15.65° |"), "[docs]"),
    ("CORRECTIONS historical VIF filled", edit_text("CORRECTIONS.md", "| 750.83 | — |", "| 750.83 | 752.5 |"), "[docs]"),
    ("CORRECTIONS ordering count", edit_text("CORRECTIONS.md", "| θ₂ > θ₃ | 24 of 24 |", "| θ₂ > θ₃ | 23 of 24 |"), "[docs]"),
    ("CORRECTIONS δ", edit_text("CORRECTIONS.md", "| δ = 90° − Cb–Cr angle | 1.913438° |", "| δ = 90° − Cb–Cr angle | 1.913400° |"), "[docs]"),
    ("CORRECTIONS counterexample", edit_text("CORRECTIONS.md", "30.2791°, 0.0000°, 1.9134°", "30.2791°, 1.9134°, 0.0000°"), "[docs]"),
    ("CORRECTIONS draft R²", edit_text("CORRECTIONS.md", "R² = 0.577822", "R² = 0.578000"), "[docs]"),
    ("CORRECTIONS geometry row missing", edit_text("CORRECTIONS.md", "| Normal n ↔ Y (acute) | 30.2791° |\n", ""), "[docs]"),
    ("CORRECTIONS.md missing", lambda r: (r / "CORRECTIONS.md").unlink(), "[docs]"),
]


def run(root, args):
    return subprocess.run([sys.executable, "-I", str(root / "scripts" / "verify_records.py"), *args],
                          capture_output=True, text=True)


def fresh_copy(tmp):
    root = Path(tempfile.mkdtemp(dir=tmp))
    for c in COPY:
        src = REPO / c
        (shutil.copytree if src.is_dir() else shutil.copy2)(src, root / c)
    return root


def git_copy(tmp):
    """A copy that is a Git repository holding only the historical README object."""
    root = fresh_copy(tmp)
    ok = subprocess.run(["git", "init", "-q", str(root)], capture_output=True).returncode == 0
    hist = subprocess.run(["git", "-C", str(REPO), "show", "4bb8bb9:README.md"], capture_output=True)
    if not ok or hist.returncode != 0:
        return None
    subprocess.run(["git", "-C", str(root), "hash-object", "-w", "--stdin"], input=hist.stdout, capture_output=True)
    return root


def optional_input(src, tmp, name):
    dst = Path(tempfile.mkdtemp(dir=tmp)) / name
    shutil.copytree(src, dst)
    return dst


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--paper2-dir")
    ap.add_argument("--paper1-dir")
    a = ap.parse_args()
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        root = fresh_copy(tmp)
        p = run(root, ["--output", str(tmp / "out-canonical")])
        results.append(("canonical files pass", p.returncode == 0 and "Status: PASS" in p.stdout))

        for n, (name, mutate, tag) in enumerate(CASES):
            root = fresh_copy(tmp)
            mutate(root)
            p = run(root, ["--output", str(tmp / f"out-{n}")])
            ok = p.returncode == 1 and tag in p.stdout
            results.append((name, ok))
            if not ok:
                print(f"--- {name}: expected {tag}\n{p.stdout[-1500:]}{p.stderr[-800:]}")

        # Historical README against its Git object.
        root = git_copy(tmp)
        if root is None:
            print("note: Git or the historical README object unavailable; Git-object cases skipped")
        else:
            p = run(root, ["--output", str(tmp / "out-git")])
            results.append(("historical README verified against Git object",
                            p.returncode == 0 and "historical README verified" in p.stdout))
            root = git_copy(tmp)
            edit_text(MANIFEST, "86dd2a49", "86dd2a40")(root)
            p = run(root, ["--output", str(tmp / "out-git-bad")])
            results.append(("historical README hash mismatch", p.returncode == 1 and "[historical_readme]" in p.stdout))

        # A failed check must not also be counted as passed.
        root = fresh_copy(tmp)
        rehashed("kodim05", swap)(root)
        out = tmp / "out-counts"
        run(root, ["--output", str(out)])
        rj = json.loads((out / "report.json").read_text())
        results.append(("failed check not counted as passed",
                        "ordering" not in rj["core_checks_passed"]
                        and any(f.startswith("[ordering]") for f in rj["failures"])))

        root = fresh_copy(tmp)
        used = tmp / "out-reused"
        used.mkdir()
        (used / "report.txt").write_text("earlier run\n")
        p = run(root, ["--output", str(used)])
        results.append(("reused output folder refused",
                        p.returncode == 1 and (used / "report.txt").read_text() == "earlier run\n"))
        p = run(root, ["--output", str(root / UP / "out")])
        results.append(("output folder inside upstream refused",
                        p.returncode == 1 and not (root / UP / "out").exists()))

        # Optional comparisons.
        if a.paper2_dir and a.paper1_dir:
            p2 = Path(a.paper2_dir)
            p2 = p2 / "PDF and JSON" if (p2 / "PDF and JSON").is_dir() else p2
            p1 = Path(a.paper1_dir)
            p1 = p1 / "baseline" if (p1 / "baseline").is_dir() else p1
            root = fresh_copy(tmp)
            args = ["--paper2-dir", str(p2), "--paper1-dir", str(p1)]
            p = run(root, args + ["--output", str(tmp / "out-opt")])
            results.append(("canonical files pass with optional comparisons",
                            p.returncode == 0 and "docs_optional" in p.stdout and "kodak_placement" in p.stdout))
            opt_cases = [
                ("Paper II byte changed", "paper2", lambda d: flip_byte("kodim08_gap_analysis.json")(d), "[paper2_integrity]"),
                ("Paper II file missing", "paper2", lambda d: (d / "kodim08_gap_analysis.json").unlink(), "[paper2_integrity]"),
                ("Paper I byte changed", "paper1", lambda d: flip_byte("kodim03_stats.json")(d), "[paper1_integrity]"),
            ]
            for n, (name, which, mutate, tag) in enumerate(opt_cases):
                d2 = optional_input(p2, tmp, "p2")
                d1 = optional_input(p1, tmp, "p1")
                mutate(d2 if which == "paper2" else d1)
                p = run(fresh_copy(tmp), ["--paper2-dir", str(d2), "--paper1-dir", str(d1),
                                          "--output", str(tmp / f"out-opt-{n}")])
                results.append((name, p.returncode == 1 and tag in p.stdout))
            doc_cases = [
                ("Kodak placement distance", edit_text("CORRECTIONS.md", "| 10.48° |", "| 21.92° |")),
                ("Kodak placement count", edit_text("CORRECTIONS.md", "[−90°, −δ] | 24 of 24 |", "[−90°, −δ] | 23 of 24 |")),
                ("Paper II column value", edit_text("CORRECTIONS.md", "| 1.003941 |", "| 1.003984 |")),
                ("Paper I column value", edit_text("CORRECTIONS.md", "| −2.369320 |", "| −2.372236 |")),
                ("README PC1–n range", edit_text("README.md", "0.99°–12.52°", "0.99°–12.25°")),
            ]
            for n, (name, mutate) in enumerate(doc_cases):
                root = fresh_copy(tmp)
                mutate(root)
                p = run(root, args + ["--output", str(tmp / f"out-optdoc-{n}")])
                results.append((name, p.returncode == 1 and "[docs_optional]" in p.stdout))
        else:
            print("note: optional comparisons not tested (supply --paper2-dir and --paper1-dir)")

    for name, ok in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    failed = sum(not ok for _, ok in results)
    print(f"\n{len(results) - failed} of {len(results)} cases behaved as intended")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
