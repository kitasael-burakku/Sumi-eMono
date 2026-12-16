"""Compile the 0.007 experimental masters, variable TTF and five static faces.

Same assembly as phase 6 (historical compiler per master, fontTools.varLib,
instancer), with 0.007 experimental names and an extra gate: in every master
the 183 approved 0.006 glyphs keep their order, outlines, components, advance
and code points, compared with the compiled 0.006 masters in build/phase6/direct.
"""
import argparse
from pathlib import Path

from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont
from fontTools.varLib import build as build_variable
from fontTools.varLib.instancer import OverlapMode, instantiateVariableFont

from build_font import ROOT, compile_master, save_font
from phase6.build import signature

SOURCE = ROOT / "sources/phase7"
OUTPUT = ROOT / "build/phase7"
DESIGNSPACE = SOURCE / "Sumi-eMono.designspace"
PHASE6_DIRECT = ROOT / "build/phase6/direct"
FAMILY = "Sumi eMono 007 Experimental"
PS = "Sumi-eMono-007Experimental"
VERSION = "0.007"
STYLES = {300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}
MASTERS = (300, 400, 700)


def font_path(style, output=OUTPUT):
    return output / f"Sumi-eMono-{style}.ttf"


def set_names(font, style, weight, *, variable=False):
    legacy_family = FAMILY if style in {"Regular", "Bold"} else f"{FAMILY} {style}"
    ps_name = f"{PS}-{'Variable' if variable else style}"
    names = {
        1: legacy_family, 2: style if style == "Bold" else "Regular",
        3: f"{ps_name};{VERSION}", 4: f"{FAMILY} Variable" if variable else f"{FAMILY} {style}",
        5: f"Version {VERSION} Experimental", 6: ps_name, 16: FAMILY, 17: style,
    }
    if variable:
        names[25] = PS
    table = font["name"]
    for record in list(table.names):
        if record.nameID in names:
            table.removeNames(record.nameID, record.platformID, record.platEncID, record.langID)
    for identifier, value in names.items():
        table.setName(value, identifier, 3, 1, 0x409)
        table.setName(value, identifier, 1, 0, 0)
    os2 = font["OS/2"]
    os2.usWeightClass = int(weight)
    os2.fsSelection &= ~((1 << 5) | (1 << 6))
    if style == "Bold":
        os2.fsSelection |= 1 << 5
    elif style == "Regular":
        os2.fsSelection |= 1 << 6
    font["head"].macStyle = 1 if style == "Bold" else 0
    panose_weight = {300: 3, 400: 5, 500: 6, 600: 7, 700: 8}[weight]
    if isinstance(os2.panose, dict):
        os2.panose["bWeight"] = panose_weight
    else:
        os2.panose.bWeight = panose_weight


def set_stat(font, weights):
    values = [{"name": STYLES[weight], "value": weight, "flags": 2 if weight == 400 else 0}
              for weight in weights]
    if 400 in weights:
        values[weights.index(400)]["linkedValue"] = 700
    buildStatTable(font, [{"tag": "wght", "name": "Weight", "values": values}], elidedFallbackName="Regular")


def validate_masters(fonts):
    """The approved 0.006 glyphs are untouched in every master."""
    for weight, font in fonts.items():
        with TTFont(font_path(STYLES[weight], PHASE6_DIRECT)) as approved:
            order = approved.getGlyphOrder()
            if font.getGlyphOrder()[:len(order)] != order:
                raise ValueError(f"{weight}: the 0.006 glyph order changed")
            new_cmap, old_cmap = font.getBestCmap(), approved.getBestCmap()
            if any(new_cmap.get(cp) != name for cp, name in old_cmap.items()):
                raise ValueError(f"{weight}: a 0.006 code point changed")
            for name in order:
                glyph, old = font["glyf"][name], approved["glyf"][name]
                if signature(glyph) != signature(old) or font["hmtx"][name] != approved["hmtx"][name]:
                    raise ValueError(f"{weight}: {name} changed structure or metrics")
                if glyph.getCoordinates(font["glyf"])[0] != old.getCoordinates(approved["glyf"])[0]:
                    raise ValueError(f"{weight}: {name} changed outline")


def build(output=OUTPUT, designspace=DESIGNSPACE):
    output = Path(output).resolve()
    forbidden = (ROOT / "build", ROOT / "build/0.006", ROOT / "build/phase6")
    if output in forbidden or output.is_relative_to(ROOT / "baselines") or \
            output.is_relative_to(ROOT / "build/0.006") or output.is_relative_to(ROOT / "build/phase6"):
        raise ValueError("Choose an experimental output directory")
    doc = DesignSpaceDocument.fromfile(designspace)
    masters = {}
    for source in doc.sources:
        weight = source.location["Weight"]
        if weight not in MASTERS or weight in masters:
            raise ValueError(f"Unexpected location {source.location}")
        font = compile_master(Path(source.path)).font
        set_names(font, source.styleName, weight)
        masters[weight] = source.font = font
    if set(masters) != set(MASTERS):
        raise ValueError("Designspace must provide the three weight masters")
    validate_masters(masters)

    vf, _, _ = build_variable(doc, exclude=["STAT"], optimize=False)
    set_names(vf, "Regular", 400, variable=True)
    set_stat(vf, list(STYLES))
    save_font(vf, font_path("Variable", output))
    direct = output / "direct"
    for weight, font in masters.items():
        set_stat(font, [weight])
        save_font(font, font_path(STYLES[weight], direct))
    for weight, style in STYLES.items():
        font = instantiateVariableFont(vf, {"wght": weight}, overlap=OverlapMode.KEEP_AND_DONT_SET_FLAGS)
        set_names(font, style, weight)
        set_stat(font, [weight])
        save_font(font, font_path(style, output))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--designspace", type=Path, default=DESIGNSPACE)
    args = parser.parse_args()
    build(args.output, args.designspace)
