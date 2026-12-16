"""Compile the editable 0.006 UFOs, variable TTF and five static instances."""
import argparse
from pathlib import Path

from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont
from fontTools.varLib import build as build_variable
from fontTools.varLib.instancer import instantiateVariableFont, OverlapMode

from build_font import FONT, ROOT, compile_master, save_font
from phase6.design import FAMILY, MASTERS, PS, SOURCE, STYLES

OUTPUT = ROOT / "build/phase6"
DESIGNSPACE = SOURCE / "Sumi-eMono.designspace"


def font_path(style, output=OUTPUT):
    return output / f"Sumi-eMono-{style}.ttf"


def set_names(font, style, weight, *, variable=False):
    legacy_family = FAMILY if style in {"Regular", "Bold"} else f"{FAMILY} {style}"
    full_name = f"{FAMILY} {style}"
    ps_name = f"{PS}-{'Variable' if variable else style}"
    names = {
        1: legacy_family, 2: style if style == "Bold" else "Regular",
        3: f"{ps_name};0.006", 4: f"{FAMILY} Variable" if variable else full_name,
        5: "Version 0.006 Experimental", 6: ps_name, 16: FAMILY, 17: style,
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
    # Keep the historical USE_TYPO_METRICS bit, and keep existing width metadata.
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


def signature(glyph):
    if glyph.isComposite():
        return tuple((component.getComponentInfo()[0], component.getComponentInfo()[1][:4])
                     for component in glyph.components)
    if not glyph.numberOfContours:
        return ()
    return tuple(glyph.endPtsOfContours), tuple(glyph.flags)


def validate_masters(fonts):
    with TTFont(FONT) as approved:
        order = approved.getGlyphOrder()
        widths = {name: approved["hmtx"][name][0] for name in order}
        for weight, font in fonts.items():
            if font.getGlyphOrder() != order or font.getBestCmap() != approved.getBestCmap():
                raise ValueError(f"{weight}: glyph order or Unicode changed")
            for name in order:
                glyph = font["glyf"][name]
                old = approved["glyf"][name]
                if signature(glyph) != signature(old) or font["hmtx"][name][0] != widths[name]:
                    raise ValueError(f"{weight}: incompatible points, components or widths in {name}")
                if weight == 400 and glyph.getCoordinates(font["glyf"]) != old.getCoordinates(approved["glyf"]):
                    raise ValueError(f"{weight}: changed outline in {name}")


def build(output, designspace=DESIGNSPACE):
    output = output.resolve()
    if output == FONT.parent or output.is_relative_to(ROOT / "baselines"):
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
