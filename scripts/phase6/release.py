"""Consolidate the approved 0.006 TTFs by changing only their name tables."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from fontTools.ttLib import TTFont

from build_font import FONT, ROOT, save_font
from phase6.build import OUTPUT as EXPERIMENTAL, font_path
from phase6.design import STYLES

APPROVED_MANIFEST = "e5481c54d7d1f1173e790160e58ad325d14d42bf7131a9f7e84863a4b5b121ab"
FAMILY = "Sumi eMono"
PS = "Sumi-eMono"
VARIABLE_PS = f"{PS}-Variable"
VERSION = "0.006"
RELEASE = ROOT / "build/0.006"
VALIDATION = RELEASE / "validation"
SPECIMENS = ROOT / "specimens/phase6-official"
STYLES_AND_VARIABLE = (*STYLES.values(), "Variable")


def official_path(style, root=RELEASE):
    return font_path(style, root / ("variable" if style == "Variable" else "static"))


def approved_digests():
    manifest = (EXPERIMENTAL / "SHA256SUMS").read_bytes()
    if sha256(manifest).hexdigest() != APPROVED_MANIFEST:
        raise ValueError("Unexpected manifest for the approved 0.006 experimental build")
    return {Path(path): digest for digest, path in
            (line.split("  ", 1) for line in manifest.decode("utf-8").splitlines())}


def approved_source(style, digests):
    file = font_path(style)
    data = file.read_bytes()
    if sha256(data).hexdigest() != digests[file.relative_to(ROOT)]:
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


def verify_name_only(original, official, style):
    if set(original.reader.keys()) != set(official.reader.keys()):
        raise ValueError(f"{style}: SFNT table set differs from approved 0.006")
    for tag in original.reader.keys():
        before, after = original.reader[tag], official.reader[tag]
        if tag == "name":
            continue
        if tag == "head":
            before, after = before[:8] + before[12:], after[:8] + after[12:]
        if before != after:
            raise ValueError(f"{style}: table {tag} differs from approved 0.006")


def consolidate(output=RELEASE):
    output = output.resolve()
    if output == FONT.parent or output.is_relative_to(EXPERIMENTAL) or output.is_relative_to(ROOT / "baselines"):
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=RELEASE)
    args = parser.parse_args()
    consolidate(args.output)
