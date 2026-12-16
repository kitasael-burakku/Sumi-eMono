"""Consolidate the approved 0.007 TTFs (7K.1) by changing only their name tables.

The six faces of build/phase7 are checked against the pinned manifest
(build/phase7/SHA256SUMS, whose own digest is APPROVED_MANIFEST); the copy in
build/0.007 differs from them in the name table only (head.checkSumAdjustment
follows from it). Every other table is compared byte for byte.
"""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from fontTools.ttLib import TTFont

from build_font import FONT, ROOT, save_font
from phase7.build import OUTPUT as EXPERIMENTAL, STYLES, font_path

APPROVED_MANIFEST = "27b11d14b5c65ec735f929ac1c97ab4206a05758296f3435ceeec33c69882221"
FAMILY = "Sumi eMono"
PS = "Sumi-eMono"
VARIABLE_PS = f"{PS}-Variable"
VERSION = "0.007"
RELEASE = ROOT / "build/0.007"
VALIDATION = RELEASE / "validation"
STYLES_AND_VARIABLE = (*STYLES.values(), "Variable")


def official_path(style, root=RELEASE):
    return font_path(style, root / ("variable" if style == "Variable" else "static"))


def approved_digests():
    manifest = (EXPERIMENTAL / "SHA256SUMS").read_bytes()
    if sha256(manifest).hexdigest() != APPROVED_MANIFEST:
        raise ValueError("Unexpected manifest for the approved 0.007 experimental build (7K.1)")
    return {Path(path): digest for digest, path in
            (line.split("  ", 1) for line in manifest.decode("utf-8").splitlines())}


def approved_source(style, digests):
    file = font_path(style)
    data = file.read_bytes()
    if sha256(data).hexdigest() != digests[file.relative_to(EXPERIMENTAL)]:
        raise ValueError(f"The approved experimental TTF changed: {file}")
    return data


def official_names(style):
    variable = style == "Variable"
    typographic_style = "Regular" if variable else style
    legacy_family = FAMILY if typographic_style in ("Regular", "Bold") else f"{FAMILY} {style}"
    ps = f"{PS}-{style}"
    return {
        1: legacy_family,
        2: "Bold" if style == "Bold" else "Regular",
        3: f"{ps};{VERSION}",
        4: f"{FAMILY} {style}",
        5: f"Version {VERSION}",
        6: ps,
        10: "Sumi eMono upright monospaced typeface.",
        16: FAMILY,
        17: typographic_style,
        **({25: VARIABLE_PS} if variable else {}),
    }


def rename(font, style):
    name = font["name"]
    replacements = official_names(style)
    if style == "Variable":
        for instance in font["fvar"].instances:
            subfamily = STYLES[instance.coordinates["wght"]]
            replacements[instance.postscriptNameID] = f"{VARIABLE_PS}-{subfamily}"
    else:
        name.removeNames(nameID=25)
    for record in name.names:
        if record.nameID in replacements:
            record.string = replacements[record.nameID]
    leftover = [r.toUnicode() for r in name.names if "xperimental" in r.toUnicode() or " 007" in r.toUnicode()]
    if leftover:
        raise ValueError(f"{style}: experimental names left: {leftover}")


def verify_name_only(original, official, style):
    if set(original.reader.keys()) != set(official.reader.keys()):
        raise ValueError(f"{style}: SFNT table set differs from approved 0.007")
    for tag in original.reader.keys():
        before, after = original.reader[tag], official.reader[tag]
        if tag == "name":
            continue
        if tag == "head":
            before, after = before[:8] + before[12:], after[:8] + after[12:]
        if before != after:
            raise ValueError(f"{style}: table {tag} differs from approved 0.007")


def consolidate(output=RELEASE):
    output = Path(output).resolve()
    if output == FONT.parent or output.is_relative_to(EXPERIMENTAL) or output.is_relative_to(ROOT / "baselines") \
            or output.is_relative_to(ROOT / "build/0.006"):
        raise ValueError("Choose a separate release output directory")
    digests = approved_digests()
    for style in STYLES_AND_VARIABLE:
        source = approved_source(style, digests)
        with TTFont(BytesIO(source), checkChecksums=2, recalcTimestamp=False, recalcBBoxes=False) as tt:
            rename(tt, style)
            stream = BytesIO()
            tt.save(stream)
        stream.seek(0)
        with TTFont(BytesIO(source)) as before, TTFont(stream, checkChecksums=2, recalcTimestamp=False,
                                                     recalcBBoxes=False) as released:
            verify_name_only(before, released, style)
            save_font(released, official_path(style, output))


def write_sums(output=RELEASE):
    lines = [f"{sha256(official_path(s, output).read_bytes()).hexdigest()}  "
             f"{official_path(s, output).relative_to(ROOT)}" for s in sorted(STYLES_AND_VARIABLE)]
    (output / "SHA256SUMS").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=RELEASE)
    args = parser.parse_args()
    consolidate(args.output)
    if args.output.resolve() == RELEASE:
        write_sums()
