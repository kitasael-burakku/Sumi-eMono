# Copyright (c) 2026 kitasa-elburakku
# SPDX-License-Identifier: MIT
"""Phase 9 closure: consolidate the approved Sumi-eMono 0.009 in build/0.009.

The author approved the 0.009 candidate after the interactive acceptance. The
six candidate TTFs (build/phase9k/0.009, made by phase9k.release from the
official 0.007) are checked against their manifest, whose own digest is pinned
here (APPROVED_MANIFEST), and copied to build/0.009/{static,variable}/ without
changing a byte. build/0.009/SHA256SUMS lists the same digests with the
official paths.

The copy is idempotent: an existing build/0.009 with the same bytes is left
as it is; one with different bytes is never overwritten.

    PYTHONPATH=scripts python -m phase9k.consolidate           # consolidate
    PYTHONPATH=scripts python -m phase9k.consolidate --check   # verify only
"""
import argparse
from hashlib import sha256

from build_font import ROOT
from phase9k.common import RELEASE as CANDIDATE
from phase9k.release import STYLES_AND_VARIABLE, face_path

OFFICIAL = ROOT / "build/0.009"
APPROVED_MANIFEST = "dac21a415353a9b3e35c4437963366f534d202c388da229439e321fd32d61660"


def digest(data):
    return sha256(data).hexdigest()


def approved_digests():
    manifest = CANDIDATE / "SHA256SUMS"
    if digest(manifest.read_bytes()) != APPROVED_MANIFEST:
        raise SystemExit(f"{manifest.relative_to(ROOT)} no es el manifiesto aprobado")
    digests = {}
    for line in manifest.read_text().splitlines():
        expected, name = line.split("  ", 1)
        digests[name] = expected
    if len(digests) != len(STYLES_AND_VARIABLE):
        raise SystemExit("El manifiesto aprobado no tiene seis caras")
    return digests


def manifest_text():
    digests = approved_digests()
    lines = [f"{digests[face_path(s, CANDIDATE).relative_to(ROOT).as_posix()]}  "
             f"{face_path(s, OFFICIAL).relative_to(ROOT).as_posix()}" for s in sorted(STYLES_AND_VARIABLE)]
    return "\n".join(lines) + "\n"


def check():
    """Every official face has the approved bytes; returns the number of faces."""
    manifest = OFFICIAL / "SHA256SUMS"
    if manifest.read_text() != manifest_text():
        raise SystemExit(f"{manifest.relative_to(ROOT)} no coincide con el manifiesto aprobado")
    for line in manifest.read_text().splitlines():
        expected, name = line.split("  ", 1)
        if digest((ROOT / name).read_bytes()) != expected:
            raise SystemExit(f"{name} alterado")
    return len(STYLES_AND_VARIABLE)


def consolidate():
    digests = approved_digests()
    copied = 0
    for style in STYLES_AND_VARIABLE:
        source = face_path(style, CANDIDATE)
        data = source.read_bytes()
        if digest(data) != digests[source.relative_to(ROOT).as_posix()]:
            raise SystemExit(f"{source.relative_to(ROOT)} no coincide con el manifiesto aprobado")
        target = face_path(style, OFFICIAL)
        if target.exists():
            if target.read_bytes() != data:
                raise SystemExit(f"{target.relative_to(ROOT)} existe con otros bytes: no se sobrescribe")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        copied += 1
    manifest = OFFICIAL / "SHA256SUMS"
    text = manifest_text()
    if manifest.exists() and manifest.read_text() != text:
        raise SystemExit(f"{manifest.relative_to(ROOT)} existe con otro contenido: no se sobrescribe")
    manifest.write_text(text)
    return copied


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check:
        copied = consolidate()
        print(f"{copied} caras copiadas a {OFFICIAL.relative_to(ROOT)}")
    print(f"{check()} caras de {OFFICIAL.relative_to(ROOT)} idénticas a la candidata aprobada")


if __name__ == "__main__":
    main()
