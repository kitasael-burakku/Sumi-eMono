"""Reproducible snapshot of 0.007 experimental as approved after review 7K.

Written before any 7K.1 change. Same scheme as phase7k.snapshot (7J): a
deterministic ZIP (sorted entries, fixed timestamps) with the sources,
generators, tests, reports, specimens and binaries of 7K, its SHA-256 and the
7K binary sums. An existing snapshot is never overwritten: the baseline is frozen.

    PYTHONPATH=scripts python -m phase7k1.snapshot           # write (once, only while build/phase7 is 7K)
    PYTHONPATH=scripts python -m phase7k1.snapshot --check   # verify the ZIP and its sums
    PYTHONPATH=scripts python -m phase7k1.snapshot --rebuild # recompile 7K from the ZIP and compare

--rebuild extracts the ZIP into a temporary directory, links the frozen inputs
it does not contain (sources/phase6, sources/masters, build/phase6, build/0.006),
checks that the UFOs match their generator and recompiles the nine TTFs, which
must equal the 7K sums byte for byte.
"""
import argparse
from hashlib import sha256
import io
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile

from build_font import ROOT

OUT = ROOT / "build/phase7k1/linea-base-7k"
ZIP = OUT / "Sumi-eMono-0.007-7K.zip"
# Binary sums of the 7K delivery as published in docs/FASE-7.md (review 7K).
SUMS_7K = {
    "Sumi-eMono-Light.ttf": "397630a75ccb731df8a4fcedc9aed974831d2c03ec9fd736711b11828252e794",
    "Sumi-eMono-Regular.ttf": "d8ac8c36dc9adc625c52781438cfea880016b3fea4f8e797194f65880bc8e6fb",
    "Sumi-eMono-Medium.ttf": "b7616af70b41bdd480ae30d9fe21a214979e5f919cace13e3636ba62e70ff9c6",
    "Sumi-eMono-SemiBold.ttf": "e3603765ddd992f69b703464cf560856792bff4227384488886919808f062a66",
    "Sumi-eMono-Bold.ttf": "5e53f6e66875495ed2f6571d0796ea1f07a076165e838d3ba0cdaa383f10ad9a",
    "Sumi-eMono-Variable.ttf": "fdec9a9d35b9cabd5cd220e49ad8dea3b5ffaf989ec1d12bee75e9cfc61da982",
    "direct/Sumi-eMono-Bold.ttf": "1f1c7ece3d454b042e04484cac27cc4bbb8a80fe6fb359cc5322d4c55e18bc73",
    "direct/Sumi-eMono-Light.ttf": "8e07cb78a579125f6d5ede187ad68462a8b1cf3a56f77542bdbdb72c28269b41",
    "direct/Sumi-eMono-Regular.ttf": "2e95d81f3261e0ce2328b456bf045f43510ef70d9f424cecc07d11f002bf378a",
    "manifest.csv": "d5188f67b56c29b9d87e9c49a8129885892790dd58030a63af90abba52face2a",
    "manifest.json": "5942ce3a6696c2d0ffd055b04a80dc948ad700a6b290531ab1c8ae3994ec78ee",
}
TREES = ("sources/phase7", "scripts", "tests/phase7", "specimens/phase7", "specimens/phase7k", "build/phase7",
         "build/phase7k")
FILES = ("phase7.mk", "phase7k.mk", "Makefile", "phase6.mk", "phase6-close.mk", "requirements.txt",
         "PROJECT_SPEC.md", *(f"docs/{p.name}" for p in sorted((ROOT / "docs").glob("FASE-7*.md"))))
# The 7J ZIP is frozen on its own (build/phase7k/linea-base-7j); its sums are kept.
SKIP = ("__pycache__", ".pyc", "phase7k1", "linea-base-7j/Sumi-eMono-0.007-7J.zip")
STAMP = (2026, 12, 14, 0, 0, 0)


def members():
    paths = [ROOT / f for f in FILES]
    for tree in TREES:
        paths += [p for p in (ROOT / tree).rglob("*") if p.is_file()]
    rel = sorted({p.relative_to(ROOT).as_posix() for p in paths})
    return [r for r in rel if not any(s in r for s in SKIP)]


def build_zip():
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for rel in members():
            info = zipfile.ZipInfo(rel, STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, (ROOT / rel).read_bytes())
    return stream.getvalue()


def check_live_binaries():
    for rel, digest in SUMS_7K.items():
        actual = sha256((ROOT / "build/phase7" / rel).read_bytes()).hexdigest()
        if actual != digest:
            sys.exit(f"build/phase7/{rel} ya no es 7K ({actual[:12]}…): la línea base debe tomarse antes del cambio")


def check():
    digest = (OUT / "SHA256SUMS").read_text().split()[0]
    data = ZIP.read_bytes()
    assert sha256(data).hexdigest() == digest, "ZIP de 7K alterado"
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for rel, expected in SUMS_7K.items():
            got = sha256(archive.read(f"build/phase7/{rel}")).hexdigest()
            assert got == expected, rel
        count = len(archive.namelist())
    print(f"línea base 7K: {ZIP.relative_to(ROOT)} OK ({count} archivos, {len(SUMS_7K)} sumas de 7K verificadas)")


def extract(base):
    """Extract the 7K tree into ``base`` with the frozen inputs linked."""
    with zipfile.ZipFile(ZIP) as archive:
        archive.extractall(base)
    for rel in ("sources/phase6", "sources/masters", "build/phase6", "build/0.006"):
        (base / rel).parent.mkdir(parents=True, exist_ok=True)
        (base / rel).symlink_to(ROOT / rel)


def rebuild():
    check()
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        extract(base)
        for rel in SUMS_7K:
            if rel.endswith(".ttf"):
                (base / "build/phase7" / rel).unlink()
        env = {"PYTHONPATH": str(base / "scripts"), "PATH": "/usr/bin:/bin"}
        for module in (["phase7.extend", "--check"], ["phase7.build"]):
            subprocess.run([sys.executable, "-m", *module], cwd=base, env=env, check=True, capture_output=True)
        for rel, expected in SUMS_7K.items():
            if rel.endswith(".ttf"):
                got = sha256((base / "build/phase7" / rel).read_bytes()).hexdigest()
                assert got == expected, f"7K no se reproduce: {rel}"
    print("línea base 7K reproducida: las 9 TTF recompiladas desde el ZIP son idénticas byte a byte")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--rebuild", action="store_true")
    args = parser.parse_args()
    if args.rebuild:
        return rebuild()
    if args.check:
        return check()
    if ZIP.exists():
        return check()
    check_live_binaries()
    OUT.mkdir(parents=True, exist_ok=True)
    data = build_zip()
    ZIP.write_bytes(data)
    (OUT / "SHA256SUMS").write_text(f"{sha256(data).hexdigest()}  {ZIP.name}\n")
    (OUT / "SHA256SUMS-7K").write_text("".join(f"{d}  {r}\n" for r, d in SUMS_7K.items()))
    check()


if __name__ == "__main__":
    main()
