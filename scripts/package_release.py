# Copyright (c) 2026 kitasa-elburakku
# SPDX-License-Identifier: MIT
"""The six release packages of Sumi-eMono 0.010, written to dist/v0.010/.

* Sumi-eMono-0.010-static.zip and Sumi-eMono-0.010-variable.zip: Sumi-eMono,
  the five static faces or the variable face of build/0.010.
* Sumi-eMonoNL-0.010-static.zip and Sumi-eMonoNL-0.010-variable.zip: the same
  for Sumi-eMono NL (build/0.010/nl).
* Sumi-eMono-0.010-web.zip: the twelve WOFF2 files of build/0.010/web.
* Sumi-eMono-0.010-source.zip: this repository (every versioned file), which
  rebuilds the 24 files of build/0.010 with `make fonts`.

Each font package holds fonts/, an internal SHA256SUMS, VARIANT, install.sh,
README.md and LEEME.md (docs/publico), OFL.txt, OFL-FAQ.txt, FONTLOG.txt,
LICENSE-MIT.txt, LICENSING.md and examples/. The web package holds fonts/,
SHA256SUMS, the same documents and examples/sumi-emono.css, without the
installer. Every font must match build/0.010/SHA256SUMS before it is packed.
The entries are sorted, with a fixed date and mode, so the same inputs give
the same bytes. dist/v0.010/SHA256SUMS lists the six ZIPs.

The source package takes every file of the repository except .git/, .venv/,
dist/, Python caches and build/, of which it takes only the pinned manifests
(PINNED_MANIFESTS, the ones .gitignore lets through).

`--check` rebuilds the packages in memory and compares them with dist/v0.010.
It also checks that the four PKGBUILDs and their .SRCINFO name the version,
the release URL and the SHA-256 of their ZIP.

    PYTHONPATH=scripts python -m package_release            # after make fonts
    PYTHONPATH=scripts python -m package_release --check
"""
import argparse
from hashlib import sha256
import io
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build_font import ROOT
from phase9.common import ARCHIVE_DATE, STYLES

VERSION = "0.010"
URL = "https://github.com/kitasael-burakku/Sumi-eMono"
OFFICIAL = ROOT / "build/0.010"
DIST = ROOT / "dist" / f"v{VERSION}"
DOCS = ROOT / "docs/publico"
INSTALLER = ROOT / "packaging/install/sumi-emono-install.sh"
PACKAGING = ROOT / "packaging/arch"
LICENCE_FILES = ("OFL.txt", "OFL-FAQ.txt", "FONTLOG.txt", "LICENSE-MIT.txt", "LICENSING.md")
FONTS = {
    # (file prefix, kind): (VARIANT key, Arch package, fonts relative to build/0.010)
    ("Sumi-eMono", "static"): ("sumi-emono-static", "ttf-sumi-emono",
                               [f"static/Sumi-eMono-{style}.ttf" for style in STYLES]),
    ("Sumi-eMono", "variable"): ("sumi-emono-variable", "ttf-sumi-emono-variable",
                                 ["variable/Sumi-eMono-Variable.ttf"]),
    ("Sumi-eMonoNL", "static"): ("sumi-emono-nl-static", "ttf-sumi-emono-nl",
                                 [f"nl/static/Sumi-eMonoNL-{style}.ttf" for style in STYLES]),
    ("Sumi-eMonoNL", "variable"): ("sumi-emono-nl-variable", "ttf-sumi-emono-nl-variable",
                                   ["nl/variable/Sumi-eMonoNL-Variable.ttf"]),
}
WEB = f"Sumi-eMono-{VERSION}-web"
SOURCE = f"Sumi-eMono-{VERSION}-source"
PINNED_MANIFESTS = ("build/0.006/SHA256SUMS", "build/0.007/SHA256SUMS", "build/0.009/SHA256SUMS",
                    "build/0.010/SHA256SUMS", "build/phase6/SHA256SUMS", "build/phase7/SHA256SUMS",
                    "build/phase9k/0.009/SHA256SUMS")
SKIPPED_DIRS = {".git", ".venv", "dist", "build", "__pycache__"}


def stem(prefix, kind):
    return f"{prefix}-{VERSION}-{kind}"


def official_digests():
    digests = {}
    for line in (OFFICIAL / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        digests[name] = expected
    return digests


def checked(relative, digests):
    path = OFFICIAL / relative
    data = path.read_bytes()
    expected = digests[f"build/{VERSION}/{relative}"]
    if sha256(data).hexdigest() != expected:
        raise SystemExit(f"{path.relative_to(ROOT)} no coincide con build/{VERSION}/SHA256SUMS")
    return data, expected


def documents(top, examples=None):
    files = {f"{top}/README.md": ((DOCS / "README.en.md").read_bytes(), 0o644),
             f"{top}/LEEME.md": ((DOCS / "README.es.md").read_bytes(), 0o644)}
    for name in LICENCE_FILES:
        files[f"{top}/{name}"] = ((ROOT / name).read_bytes(), 0o644)
    for example in sorted((DOCS / "examples").iterdir()):
        if examples is None or example.name in examples:
            files[f"{top}/examples/{example.name}"] = (example.read_bytes(), 0o644)
    return files


def font_package(prefix, kind, digests):
    key, _, fonts = FONTS[prefix, kind]
    top = stem(prefix, kind)
    files, sums = {}, []
    for relative in fonts:
        data, expected = checked(relative, digests)
        name = relative.rsplit("/", 1)[1]
        files[f"{top}/fonts/{name}"] = (data, 0o644)
        sums.append(f"{expected}  fonts/{name}\n")
    files[f"{top}/SHA256SUMS"] = ("".join(sums).encode(), 0o644)
    files[f"{top}/VARIANT"] = (f"{key} {VERSION}\n".encode(), 0o644)
    files[f"{top}/install.sh"] = (INSTALLER.read_bytes(), 0o755)
    files.update(documents(top))
    return files


def web_package(digests):
    files, sums = {}, []
    for name in sorted(n for n in digests if n.endswith(".woff2")):
        relative = name.split(f"build/{VERSION}/", 1)[1]
        data, expected = checked(relative, digests)
        base = relative.rsplit("/", 1)[1]
        files[f"{WEB}/fonts/{base}"] = (data, 0o644)
        sums.append(f"{expected}  fonts/{base}\n")
    if len(sums) != 12:
        raise SystemExit(f"se esperaban 12 WOFF2, hay {len(sums)}")
    files[f"{WEB}/SHA256SUMS"] = ("".join(sums).encode(), 0o644)
    files.update(documents(WEB, examples={"sumi-emono.css"}))
    return files


def source_files():
    """Every file of the repository, as `git ls-files` lists them in a clean clone."""
    names = list(PINNED_MANIFESTS)
    for path in ROOT.rglob("*"):
        relative = path.relative_to(ROOT)
        if not path.is_file() or path.suffix == ".pyc" or SKIPPED_DIRS & set(relative.parts[:-1]):
            continue
        names.append(relative.as_posix())
    return sorted(names)


def source_package():
    files = {}
    for name in source_files():
        path = ROOT / name
        mode = 0o755 if path.stat().st_mode & 0o111 else 0o644
        files[f"{SOURCE}/{name}"] = (path.read_bytes(), mode)
    return files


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
    packages = {f"{stem(*key)}.zip": zip_bytes(font_package(*key, digests)) for key in FONTS}
    packages[f"{WEB}.zip"] = zip_bytes(web_package(digests))
    packages[f"{SOURCE}.zip"] = zip_bytes(source_package())
    return packages


def check_pkgbuilds(packages):
    for (prefix, kind), (_, package, _) in FONTS.items():
        name = f"{stem(prefix, kind)}.zip"
        digest = sha256(packages[name]).hexdigest()
        folder = PACKAGING / package
        pkgbuild, srcinfo = (folder / "PKGBUILD").read_text(), (folder / ".SRCINFO").read_text()
        expected = {
            "pkgname": f"\npkgname={package}\n" in pkgbuild,
            "pkgver": f"\npkgver={VERSION}\n" in pkgbuild,
            "url": f'\nurl="{URL}"\n' in pkgbuild,
            "source": f'source=("$url/releases/download/v$pkgver/{prefix}-$pkgver-{kind}.zip")' in pkgbuild,
            "sha256sums": f"sha256sums=('{digest}')" in pkgbuild,
            ".SRCINFO pkgver": f"\tpkgver = {VERSION}\n" in srcinfo,
            ".SRCINFO source": f"\tsource = {URL}/releases/download/v{VERSION}/{name}\n" in srcinfo,
            ".SRCINFO sha256sums": f"\tsha256sums = {digest}\n" in srcinfo,
        }
        if problems := [field for field, ok in expected.items() if not ok]:
            raise SystemExit(f"{package}: {', '.join(problems)} no corresponde a {name}")
        print(f"{package}: PKGBUILD y .SRCINFO apuntan a {name} ({digest[:12]}…)")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true",
                        help="compare a second build with dist/ and check the PKGBUILDs instead of writing")
    args = parser.parse_args()
    packages = build()
    if args.check:
        for name, data in packages.items():
            if (DIST / name).read_bytes() != data:
                raise SystemExit(f"{name}: una segunda generación da otros bytes")
            print(f"{name}: reproducible ({len(data)} bytes)")
        check_pkgbuilds(packages)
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
