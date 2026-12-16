# Copyright (c) 2026 kitasa-elburakku
# SPDX-License-Identifier: MIT
"""The two release packages of Sumi-eMono 0.009, written to dist/v0.009/.

* Sumi-eMono-0.009-static.zip: the five static faces of build/0.009.
* Sumi-eMono-0.009-variable.zip: the variable face of build/0.009.

Each holds fonts/, an internal SHA256SUMS, VARIANT, install.sh, README.md and
LEEME.md (docs/publico), OFL.txt, OFL-FAQ.txt, FONTLOG.txt, LICENSE-MIT.txt,
LICENSING.md and examples/. Every TTF must match build/0.009/SHA256SUMS before
it is packed. The entries are sorted, with a fixed date and mode, so the same
inputs give the same bytes. dist/v0.009/SHA256SUMS lists the two ZIPs.

    PYTHONPATH=scripts python -m package_release            # after make fonts
    PYTHONPATH=scripts python -m package_release --check    # rebuild in memory and compare
"""
import argparse
from hashlib import sha256
import io
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build_font import ROOT
from phase9.common import ARCHIVE_DATE, STYLES

VERSION = "0.009"
OFFICIAL = ROOT / "build/0.009"
DIST = ROOT / "dist" / f"v{VERSION}"
DOCS = ROOT / "docs/publico"
INSTALLER = ROOT / "packaging/install/sumi-emono-install.sh"
LICENCE_FILES = ("OFL.txt", "OFL-FAQ.txt", "FONTLOG.txt", "LICENSE-MIT.txt", "LICENSING.md")
VARIANTS = {
    "static": ("sumi-emono-static", [f"static/Sumi-eMono-{style}.ttf" for style in STYLES]),
    "variable": ("sumi-emono-variable", ["variable/Sumi-eMono-Variable.ttf"]),
}


def official_digests():
    digests = {}
    for line in (OFFICIAL / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        digests[name] = expected
    return digests


def package_files(kind, digests):
    key, fonts = VARIANTS[kind]
    stem = f"Sumi-eMono-{VERSION}-{kind}"
    files, sums = {}, []
    for relative in fonts:
        path = OFFICIAL / relative
        data = path.read_bytes()
        expected = digests[f"build/0.009/{relative}"]
        if sha256(data).hexdigest() != expected:
            raise SystemExit(f"{path.relative_to(ROOT)} no coincide con build/0.009/SHA256SUMS")
        files[f"{stem}/fonts/{path.name}"] = (data, 0o644)
        sums.append(f"{expected}  fonts/{path.name}\n")
    files[f"{stem}/SHA256SUMS"] = ("".join(sums).encode(), 0o644)
    files[f"{stem}/VARIANT"] = (f"{key} {VERSION}\n".encode(), 0o644)
    files[f"{stem}/install.sh"] = (INSTALLER.read_bytes(), 0o755)
    files[f"{stem}/README.md"] = ((DOCS / "README.en.md").read_bytes(), 0o644)
    files[f"{stem}/LEEME.md"] = ((DOCS / "README.es.md").read_bytes(), 0o644)
    for name in LICENCE_FILES:
        files[f"{stem}/{name}"] = ((ROOT / name).read_bytes(), 0o644)
    for example in sorted((DOCS / "examples").iterdir()):
        files[f"{stem}/examples/{example.name}"] = (example.read_bytes(), 0o644)
    return f"{stem}.zip", files


def zip_bytes(files):
    stream = io.BytesIO()
    with ZipFile(stream, "w") as archive:
        for name in sorted(files):
            data, mode = files[name]
            info = ZipInfo(name, ARCHIVE_DATE)
            info.create_system = 3
            info.external_attr = (0o100000 | mode) << 16
            archive.writestr(info, data, ZIP_DEFLATED, compresslevel=9)
    with ZipFile(io.BytesIO(stream.getvalue())) as check:
        if broken := check.testzip():
            raise SystemExit(f"Entrada dañada: {broken}")
    return stream.getvalue()


def build():
    digests = official_digests()
    packages = {}
    for kind in VARIANTS:
        name, files = package_files(kind, digests)
        packages[name] = zip_bytes(files)
    return packages


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="compare a second build with dist/ instead of writing")
    args = parser.parse_args()
    packages = build()
    if args.check:
        for name, data in packages.items():
            if (DIST / name).read_bytes() != data:
                raise SystemExit(f"{name}: una segunda generación da otros bytes")
            print(f"{name}: reproducible ({len(data)} bytes)")
        return
    DIST.mkdir(parents=True, exist_ok=True)
    sums = []
    for name, data in packages.items():
        (DIST / name).write_bytes(data)
        sums.append(f"{sha256(data).hexdigest()}  {name}\n")
        print(f"{name}: {len(data)} bytes")
    (DIST / "SHA256SUMS").write_text("".join(sums))


if __name__ == "__main__":
    main()
