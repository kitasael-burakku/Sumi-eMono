"""Shared constants of the distribution tooling (phase 9, updated in 9K).

Phase 9 prepared the distribution of the official 0.007 and 0.008; its
records stay in build/phase9 and are no longer rewritten. Since 9K the same
tools package Sumi-eMono 0.009 and the local-only Nerd Font Mono 0.008, and
write everything to build/phase9k. At the phase 9 closure 0.009 became the
official family in build/0.009 (phase9k.consolidate: the approved candidate
bytes, unchanged). The official TTFs are never rewritten.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

from build_font import ROOT

OUT = ROOT / "build/phase9k"
PHASE9_RECORDS = ROOT / "build/phase9"  # phase 9 reports on 0.007/0.008, frozen
PACKAGING = ROOT / "packaging"
PUBLIC_DOCS = ROOT / "docs/publico"
STYLES = ("Light", "Regular", "Medium", "SemiBold", "Bold")
# Fixed timestamp of every generated archive entry: the creation date already
# recorded in head.created of the official faces (2026-12-14 00:00 UTC).
ARCHIVE_DATE = (2026, 12, 14, 0, 0, 0)
SOURCE_DATE_EPOCH = 1797206400


@dataclass(frozen=True)
class Variant:
    key: str          # installer / candidate identifier
    family: str       # typographic family (name ID 16)
    version: str
    prefix: str       # file and PostScript prefix
    variable: bool
    package: str      # provisional Arch package name
    nerd: bool
    release_dir: str  # folder with static/ and variable/

    @property
    def release(self):
        return ROOT / self.release_dir

    @property
    def files(self):
        if self.variable:
            return [self.release / "variable" / f"{self.prefix}-Variable.ttf"]
        return [self.release / "static" / f"{self.prefix}-{style}.ttf" for style in STYLES]

    @property
    def stem(self):
        return f"{self.prefix}-{self.version}-{'variable' if self.variable else 'static'}"

    @property
    def sibling(self):
        """The alternative of the same family (static <-> variable)."""
        return next(v for v in VARIANTS.values() if v.family == self.family and v.variable != self.variable)


VARIANTS = {v.key: v for v in (
    Variant("sumi-emono-static", "Sumi-eMono", "0.009", "Sumi-eMono", False, "ttf-sumi-emono", False,
            "build/0.009"),
    Variant("sumi-emono-variable", "Sumi-eMono", "0.009", "Sumi-eMono", True, "ttf-sumi-emono-variable", False,
            "build/0.009"),
    Variant("sumi-emono-nerd-static", "Sumi eMono Nerd Font Mono", "0.008", "Sumi-eMonoNerdFontMono", False,
            "ttf-sumi-emono-nerd", True, "build/0.008"),
    Variant("sumi-emono-nerd-variable", "Sumi eMono Nerd Font Mono", "0.008", "Sumi-eMonoNerdFontMono", True,
            "ttf-sumi-emono-nerd-variable", True, "build/0.008"),
)}

# The manifests the packaged faces are checked against: the official 0.009
# (consolidated from the approved candidate) and the closed 0.008.
# The tooling refuses to package a TTF that does not match its manifest.
RELEASE_MANIFESTS = {
    "0.009": ROOT / "build/0.009/SHA256SUMS",
    "0.008": ROOT / "build/0.008/SHA256SUMS",
}


def fc_family(name):
    """A family name for Fontconfig's pattern syntax (fc-match, fc-list, FcNameParse):
    an unescaped "-" starts a size list, so "Sumi-eMono" alone parses as family
    "Sumi". Names passed through APIs (Kitty, Qt, Pango, CSS, <family> in XML)
    need no escape."""
    return name.replace("-", "\\-")


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def release_digests():
    """{absolute path: sha256} of the twelve packaged TTFs, checked against their manifests."""
    result = {}
    for manifest in RELEASE_MANIFESTS.values():
        for line in manifest.read_text().splitlines():
            expected, name = line.split("  ", 1)
            path = ROOT / name
            actual = digest(path)
            if actual != expected:
                raise ValueError(f"{name}: no coincide con {manifest.relative_to(ROOT)}")
            result[path] = expected
    return result


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def rel(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()
