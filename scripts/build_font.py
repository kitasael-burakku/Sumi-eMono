"""Compile the cubic Regular UFO to a deterministic TrueType font."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.roundTools import otRound
from fontTools.misc.timeTools import epoch_diff
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ufoLib import UFOReader

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "sources/masters/Sumi-eMono-Regular.ufo"
FONT = ROOT / "build/Sumi-eMono-Regular-0.005.ttf"
APPROVED_FONT = ROOT / "build/Sumi-eMono-Regular.ttf"
APPROVED_BASELINE = ROOT / "baselines/Sumi-eMono-0.003.zip"
PHASE3_FONT = ROOT / "build/Sumi-eMono-Regular-Phase3.ttf"
PHASE3_BASELINE = ROOT / "baselines/Sumi-eMono-0.004.zip"
PHASE3_RELEASE_FONT = ROOT / "build/Sumi-eMono-Regular-0.004.ttf"
PHASE4_FONT = ROOT / "build/Sumi-eMono-Regular-Phase4.ttf"
PHASE4_BASELINE = ROOT / "baselines/Sumi-eMono-0.005.zip"
LIGATURE_KEY = "com.sumiEmono.ligatures"
OPERATOR_KEY = "com.sumiEmono.operatorBoundaries"


def operator_features(sequences, boundaries, cmap, order, widths):
    """Match an entire operator run with individual glyphs and advances."""
    rules = []
    boundary_names = [cmap[ord(char)] for char in boundaries]
    mark_names = [name for name in cmap.values() if widths[name] == 0]
    for index, (sequence, target) in enumerate(sorted(sequences.items(), key=lambda pair: (-len(pair[0]), pair[0]))):
        if (len(sequence) < 2 or not set(sequence) <= set(boundaries) or target not in order
                or widths[target] != widths["operator.spacer"] or target in cmap.values()):
            raise ValueError(f"Invalid operator ligature: {sequence!r} -> {target}")
        names = [cmap[ord(char)] for char in sequence]
        rules.append((names, target, f"DrawOperator{index}"))

    space = "@OperatorRun = [" + " ".join(boundary_names) + "];"
    suffix = "@OperatorSuffix = [@OperatorRun " + " ".join(mark_names) + "];"
    declarations = [space, suffix, "lookup EmptyCell { sub @OperatorRun by operator.spacer; } EmptyCell;"]
    contextual = ["feature calt {", "ignore sub @OperatorRun @OperatorRun';"]
    for names, target, lookup in rules:
        declarations.append(f"lookup {lookup} {{ sub {names[-1]} by {target}; }} {lookup};")
        marked = " ".join(f"{name}'" for name in names)
        contextual.append(f"ignore sub {marked} @OperatorSuffix;")
        spacers = " ".join(f"{name}' lookup EmptyCell" for name in names[:-1])
        contextual.append(f"sub {spacers} {names[-1]}' lookup {lookup};")
    return "\n".join(("", *declarations, *contextual, "} calt;"))


def top_mark_features(anchors):
    """Compile the UFO's top and _top anchors into mark and mkmk lookups."""
    marks, bases, stacks = [], [], []
    for name, points in anchors.items():
        if "_top" in points:
            marks.append(f"markClass {name} <anchor {points['_top']}> @TopMarks;")
            if "top" in points:
                stacks.append(f"pos mark {name} <anchor {points['top']}> mark @TopMarks;")
        elif "top" in points:
            bases.append(f"pos base {name} <anchor {points['top']}> mark @TopMarks;")
    if not marks:
        return ""
    return "\n".join((
        "", *marks, "feature mark {", *bases, "} mark;",
        "feature mkmk {", *stacks, "} mkmk;",
    ))


def compile_master(master: Path = MASTER) -> FontBuilder:
    with UFOReader(master) as reader:
        info = SimpleNamespace()
        reader.readInfo(info)
        glyph_set = reader.getGlyphSet()
        lib = reader.readLib()
        order = lib["public.glyphOrder"]
        if order[0] != ".notdef" or len(order) != len(glyph_set) or set(order) != set(glyph_set.keys()):
            raise ValueError("public.glyphOrder must list each glyph once, starting with .notdef")

        glyphs, widths, cmap, anchors = {}, {}, {}, {}
        for name in order:
            glyph = glyph_set[name]
            pen = TTGlyphPen(glyph_set, handleOverflowingTransforms=False)
            # Preserve the shallow extrema of the wave after TrueType rounding.
            glyph.draw(Cu2QuPen(pen, max_err=info.unitsPerEm / 2000))
            glyphs[name] = pen.glyph()
            widths[name] = glyph.width
            anchors[name] = {
                anchor["name"]: f"{otRound(anchor['x'])} {otRound(anchor['y'])}"
                for anchor in getattr(glyph, "anchors", [])
            }
            for codepoint in getattr(glyph, "unicodes", []):
                if codepoint in cmap:
                    raise ValueError(f"Duplicate Unicode mapping: U+{codepoint:04X}")
                cmap[codepoint] = name

        builder = FontBuilder(info.unitsPerEm, isTTF=True)
        builder.setupGlyphOrder(order)
        builder.setupCharacterMap(cmap)
        builder.setupGlyf(glyphs)
        builder.setupHorizontalMetrics({
            name: (widths[name], getattr(glyph, "xMin", 0))
            for name, glyph in glyphs.items()
        })
        builder.setupHorizontalHeader(
            ascent=info.openTypeHheaAscender, descent=info.openTypeHheaDescender,
            lineGap=info.openTypeHheaLineGap,
        )
        builder.setupNameTable({
            "familyName": info.familyName,
            "styleName": info.styleName,
            "uniqueFontIdentifier": info.openTypeNameUniqueID,
            "fullName": info.postscriptFullName,
            "psName": info.postscriptFontName,
            "version": info.openTypeNameVersion,
            "description": info.openTypeNameDescription,
        })
        panose_fields = (
            "bFamilyType", "bSerifStyle", "bWeight", "bProportion", "bContrast",
            "bStrokeVariation", "bArmStyle", "bLetterForm", "bMidline", "bXHeight",
        )
        builder.setupOS2(
            version=4, usWeightClass=info.openTypeOS2WeightClass,
            usWidthClass=info.openTypeOS2WidthClass, fsType=sum(1 << bit for bit in info.openTypeOS2Type),
            fsSelection=(1 << 6) | sum(1 << bit for bit in info.openTypeOS2Selection),
            sTypoAscender=info.openTypeOS2TypoAscender, sTypoDescender=info.openTypeOS2TypoDescender,
            sTypoLineGap=info.openTypeOS2TypoLineGap, usWinAscent=info.openTypeOS2WinAscent,
            usWinDescent=info.openTypeOS2WinDescent, sCapHeight=info.capHeight, sxHeight=info.xHeight,
            panose=dict(zip(panose_fields, info.openTypeOS2Panose, strict=True)),
        )
        builder.setupPost(
            italicAngle=info.italicAngle, isFixedPitch=int(info.postscriptIsFixedPitch),
            underlinePosition=info.postscriptUnderlinePosition,
            underlineThickness=info.postscriptUnderlineThickness,
        )
        created = datetime.strptime(info.openTypeHeadCreated, "%Y/%m/%d %H:%M:%S")
        mac_time = int(created.replace(tzinfo=timezone.utc).timestamp()) - epoch_diff
        builder.updateHead(
            created=mac_time, modified=mac_time,
            fontRevision=info.versionMajor + info.versionMinor / 1000,
        )
        builder.font.recalcTimestamp = False
        features = reader.readFeatures() + top_mark_features(anchors)
        if LIGATURE_KEY in lib:
            features += operator_features(lib[LIGATURE_KEY], lib[OPERATOR_KEY], cmap, order, widths)
        addOpenTypeFeaturesFromString(builder.font, features, filename=str(master / "features.fea"))

    return builder


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--master", type=Path, default=MASTER)
    parser.add_argument("--output", type=Path, default=FONT)
    args = parser.parse_args()
    builder = compile_master(args.master)
    save_font(builder, args.output)


def save_font(font, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        staged = Path(tmp) / output.name
        font.save(staged)
        staged.replace(output)
    print(output)


if __name__ == "__main__":
    main()
