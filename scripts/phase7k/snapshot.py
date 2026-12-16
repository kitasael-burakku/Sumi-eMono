"""Reproducible snapshot of the 0.007 experimental delivery approved for review (7J).

Writes build/phase7k/linea-base-7j/: a deterministic ZIP (sorted entries, fixed
timestamps) with the sources, generators, tests, reports, specimens and the
compiled binaries of 7J, plus its SHA-256 and the 7J binary sums. Refuses to
overwrite an existing snapshot whose content differs: the baseline is frozen.

    PYTHONPATH=scripts python -m phase7k.snapshot          # write (once)
    PYTHONPATH=scripts python -m phase7k.snapshot --check  # verify the ZIP and its sums
    PYTHONPATH=scripts python -m phase7k.snapshot --rebuild  # recompile 7J from the ZIP and compare

--rebuild extracts the ZIP into a temporary directory, links the frozen inputs
it does not contain (sources/phase6, sources/masters, build/phase6, build/0.006),
checks that the UFOs match their generator and recompiles the nine TTFs, which
must equal the 7J sums byte for byte.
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

OUT = ROOT / "build/phase7k/linea-base-7j"
ZIP = OUT / "Sumi-eMono-0.007-7J.zip"
# Binary sums of the 7J delivery as published in docs/FASE-7.md.
SUMS_7J = {
    "Sumi-eMono-Light.ttf": "fab543eb08e6da0317df5b470478c7ff6fda9fbfe1284e9e5e9daa37a21a8ba4",
    "Sumi-eMono-Regular.ttf": "387c857d4e18914804d6a3305741bc2d3cb6f61e6fea07a6193338b16fcece5e",
    "Sumi-eMono-Medium.ttf": "568d66e71a0dcb76b104fdfd95ef4d5dbe9d6be6aad610188bfbb9d6d2f467a3",
    "Sumi-eMono-SemiBold.ttf": "9db0c46b9c6686f1f0e0d9f96838ff15a923b1bcf6f7c789c13392cb6b740eec",
    "Sumi-eMono-Bold.ttf": "0cf3fdab834864fc1a211de4a1cee4b69c77fd9bbd8312d03fc781ca48a49bde",
    "Sumi-eMono-Variable.ttf": "e87d372877cfe99f3c38542882632fe05e4606a683bb04ad45d5bca3768c529a",
    "direct/Sumi-eMono-Bold.ttf": "5aed2013697d20de84b5481f7ec1faca30e6b9ee874c3c0a51a477b1bfe1d1ef",
    "direct/Sumi-eMono-Light.ttf": "ae9d6533c3cf2983562135cda6b5f01e7d478c132f10a9ac9ec0bf8019f6cd05",
    "direct/Sumi-eMono-Regular.ttf": "12705998e22c51a11f8f0be6af5f2ec26fafa3d819377fc9c8c9784ae1775b70",
    "manifest.csv": "972e72e047032927f38ce66b6955f128c16caabe90da38f910a76628be6f2d56",
    "manifest.json": "c8e5153a53276f6efa10e93028d10d608973707290f3cd852503ba31128d5cd2",
}
TREES = ("sources/phase7", "scripts", "tests/phase7", "specimens/phase7", "build/phase7")
FILES = ("phase7.mk", "Makefile", "phase6.mk", "phase6-close.mk", "requirements.txt", "PROJECT_SPEC.md",
         *(f"docs/{p.name}" for p in sorted((ROOT / "docs").glob("FASE-7*.md"))))
SKIP = ("__pycache__", ".pyc", "phase7k")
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
    for rel, digest in SUMS_7J.items():
        actual = sha256((ROOT / "build/phase7" / rel).read_bytes()).hexdigest()
        if actual != digest:
            sys.exit(f"build/phase7/{rel} ya no es 7J ({actual[:12]}…): la línea base debe tomarse antes del cambio")


def check():
    digest = (OUT / "SHA256SUMS").read_text().split()[0]
    data = ZIP.read_bytes()
    assert sha256(data).hexdigest() == digest, "ZIP de 7J alterado"
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for rel, expected in SUMS_7J.items():
            got = sha256(archive.read(f"build/phase7/{rel}")).hexdigest()
            assert got == expected, rel
        count = len(archive.namelist())
    print(f"línea base 7J: {ZIP.relative_to(ROOT)} OK ({count} archivos, {len(SUMS_7J)} sumas de 7J verificadas)")


def rebuild():
    check()
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        with zipfile.ZipFile(ZIP) as archive:
            archive.extractall(base)
        for rel in ("sources/phase6", "sources/masters", "build/phase6", "build/0.006"):
            (base / rel).parent.mkdir(parents=True, exist_ok=True)
            (base / rel).symlink_to(ROOT / rel)
        for rel in SUMS_7J:
            if rel.endswith(".ttf"):
                (base / "build/phase7" / rel).unlink()
        env = {"PYTHONPATH": str(base / "scripts"), "PATH": "/usr/bin:/bin"}
        for module in (["phase7.extend", "--check"], ["phase7.build"]):
            subprocess.run([sys.executable, "-m", *module], cwd=base, env=env, check=True, capture_output=True)
        for rel, expected in SUMS_7J.items():
            if rel.endswith(".ttf"):
                got = sha256((base / "build/phase7" / rel).read_bytes()).hexdigest()
                assert got == expected, f"7J no se reproduce: {rel}"
    print("línea base 7J reproducida: las 9 TTF recompiladas desde el ZIP son idénticas byte a byte")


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
    (OUT / "SHA256SUMS-7J").write_text("".join(f"{d}  {r}\n" for r, d in SUMS_7J.items()))
    check()


if __name__ == "__main__":
    main()
