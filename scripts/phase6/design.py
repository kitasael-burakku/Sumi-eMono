"""Draft matched quadratic weight masters from the approved drawing.

Run once for the pilot and once for the full draft. Edit the resulting UFOs
for subsequent design work. Building fonts does not regenerate these sources.
"""
import argparse
from copy import deepcopy
from math import hypot
from pathlib import Path
import plistlib
from xml.etree import ElementTree as ET

from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, InstanceDescriptor, SourceDescriptor
from fontTools.misc.roundTools import otRound
from fontTools.pens.recordingPen import RecordingPointPen
from fontTools.ttLib import TTFont
from fontTools.ufoLib import UFOReader

from build_font import FONT, LIGATURE_KEY, MASTER, ROOT

SOURCE = ROOT / "sources/phase6"
FAMILY = "Sumi eMono 006 Experimental"
PS = "Sumi-eMono-006Experimental"
STYLES = {300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}
MASTERS = (300, 400, 700)
PILOT = "HOAMILJBRSaegnmorilj01258~-<>=!ñáíü"
COMBINING = {"acutecomb", "gravecomb", "tildecomb", "uni0302", "uni0308"}
PILOT_LIGATURES = ("~>", "->", ">=", "!=", "<~~>", "===>")

# Per-glyph stroke compensation in the horizontal/vertical directions. The
# bowl openings and tight joins need smaller changes than clear vertical stems.
OPTICAL = {
    "A": (1, .82), "B": (.92, .73), "R": (.94, .78), "P": (.98, .81),
    "D": (1, .86), "G": (.97, .82), "M": (.92, .79), "W": (.95, .77),
    "S": (.9, .92), "e": (.81, .65), "a": (.96, .84), "g": (.89, .76),
    "m": (.68, .9), "n": (.95, .91), "r": (.93, .87), "s": (.9, .86),
    "zero": (.87, .76), "zero.alt": (.87, .76), "eight": (.91, .72),
    "two": (.96, .82), "five": (.94, .84), "l": (1, .8),
    ".notdef": (.52, .68), "guillemotleft": (.58, .68), "guillemotright": (.58, .68),
    "at": (.65, .66), "ampersand": (.79, .75), "percent": (.82, .8),
    "numbersign": (.93, .74), "dollar": (.88, .77), "question": (.92, .82),
    "equal": (.85, .71), "asciitilde": (.84, .79), "ellipsis": (.64, .75),
    "acutecomb": (.68, .59), "gravecomb": (.68, .59), "uni0302": (.65, .64),
    "tildecomb": (.66, .64), "uni0308": (.59, .6),
}

# Broad displacements maintain optical gaps as stroke widths change.
# Coordinates are in the Regular drawing, deltas are for Bold.
RELIEF = {
    "e": [(435, 180, 145, -2, 12), (418, 65, 105, 3, -5)],
    "a": [(361, 216, 130, -8, 1)],
    "g": [(413, 162, 113, -8, 7), (326, -128, 176, 7, -4)],
    "m": [(221, 221, 95, -5, 0), (397, 235, 92, 5, 0)],
    "B": [(326, 356, 160, 7, 4), (346, 185, 152, 7, -4)],
    "R": [(338, 438, 152, 6, 0), (401, 171, 119, 10, -1)],
    "P": [(342, 435, 157, 7, 3)],
    "eight": [(304, 438, 115, 0, 8), (307, 184, 145, 0, -6)],
    "zero": [(419, 468, 115, 6, 2), (181, 168, 110, -6, -2)],
    "M": [(297, 272, 124, 0, 11)],
    "l": [(366, 286, 110, 9, 1)],
    "one": [(166, 434, 103, -4, 3)],
}


# Preserve the junction geometry where a round cap meets a stem or two strokes
# meet in a narrow valley. A smooth radial blend keeps the adjacent ink growing.
JOINS = {
    "A": [(299, 475, 133), (233, 278, 89), (367, 283, 89)],
    "M": [(165, 435, 112), (307, 417, 92), (425, 397, 92)],
    "n": [(179, 425, 90)], "m": [(142, 419, 85)],
    "g": [(379, 85, 80)], "a": [(402, 417, 106), (405, 76, 120)],
    "L": [(164, 75, 110)], "r": [(176, 426, 115)],
    "zero": [(199, 201, 83), (405, 405, 83)],
    "one": [(268, 452, 85)], "two": [(267, 118, 76)],
    "B": [(193, 326, 148)],
    "u": [(396, 53, 85)],
    "asciitilde_greater.liga": [(322, 264, 75), (322, 366, 75)],
    "exclam_equal.liga": [(-48, 346, 74), (27, 268, 74), (150, 444, 67)],
    "op.left.wave.wave.right.liga": [(-1560, 381, 128), (356, 238, 96)],
    "zero.alt": [(199, 201, 102), (405, 405, 103)],
    "one.alt": [(268, 452, 105), (330, 44, 145)],
    "M.refined": [(171, 425, 112), (305, 442, 109), (433, 444, 148), (165, 476, 98)],
    "K": [(196, 409, 104)], "N": [(192, 393, 110), (413, 232, 128)],
    "Q": [(314, 102, 107), (402, 165, 110)], "V": [(293, 213, 100)],
    "W": [(191, 290, 102), (420, 253, 148), (189, 248, 145)],
    "Z": [(223, 114, 105), (374, 522, 101)],
    "b": [(175, 34, 98), (170, 415, 120)], "d": [(394, 471, 105), (410, 80, 121)], "h": [(197, 448, 103)],
    "p": [(189, 431, 104), (196, 16, 105)], "q": [(383, 42, 103)],
    "v": [(290, 170, 102)], "w": [(193, 223, 97), (307, 181, 105), (418, 207, 145), (189, 185, 135)],
    "y": [(294, 172, 106)], "z": [(256, 110, 102), (344, 363, 102)],
    "six": [(185, 368, 106)], "nine": [(378, 238, 105)],
    "dollar": [(255, 504, 110), (260, 402, 103)],
    "asterisk": [(180, 505, 71), (240, 600, 72), (240, 409, 72),
                 (359, 408, 72), (358, 600, 72), (420, 504, 71)],
    "at": [(448, 198, 120), (454, 436, 109), (467, 385, 96)],
    "notequal": [(270, 334, 90), (339, 278, 93), (401, 443, 101), (243, 188, 117)],
    "arrowright": [(350, 367, 106), (348, 256, 105)],
    "arrowleft": [(252, 256, 105), (250, 367, 106)],
    "op.left.wave.liga": [(-334, 409, 118)],
    "op.wave.wave.right.liga": [(296, 190, 115), (405, 315, 155)],
    "op.left.wave.wave.liga": [(-895, 443, 112), (-1007, 315, 176)],
    "op.wave.right.right.liga": [(-40, 248, 110)],
    "op.left.left.wave.liga": [(-555, 390, 118)],
    "op.wave.wave.right.right.liga": [(-78, 218, 114)],
    "op.left.left.wave.wave.liga": [(-1118, 421, 112), (-1206, 315, 175)],
    "op.bar.right.liga": [(-283, 315, 124)],
    "op.left.bar.liga": [(283, 315, 124)],
}


def unit(vector):
    return vector / abs(vector) if vector else 0j


def contour_points(glyph, glyf):
    pen = RecordingPointPen()
    glyph.drawPoints(pen, glyf)
    contours = []
    for command, args, _ in pen.value:
        if command == "beginPath":
            contours.append([])
        if command == "addPoint":
            xy, segment, *_ = args
            contours[-1].append((complex(*xy), segment))
    return contours


def nearby_vector(contour, index, step, distance=24):
    origin = contour[index][0]
    last = origin
    travelled = 0
    for i in range(1, len(contour)):
        point = contour[(index + i * step) % len(contour)][0]
        length = abs(point - last)
        if travelled + length >= distance:
            return last + (point - last) * ((distance - travelled) / length) - origin
        travelled += length
        last = point
    return last - origin


def deformation(name, contours, weight, token):
    if weight == 400:
        return contours
    distance = -11 if weight == 300 else 23
    mix = distance / 23
    marks = name in COMBINING
    if token:
        # Keep thin parallel rules and chevrons distinct at four-cell lengths.
        scales = (.77, .51) if "=" in token else (.83, .77)
    else:
        scales = OPTICAL.get(name, (1, .87))
    moved = []
    points_all = [p for contour in contours for p, _ in contour]
    bottom = min(p.imag for p in points_all)
    top = max(p.imag for p in points_all)
    left = min(p.real for p in points_all)
    right = max(p.real for p in points_all)
    for contour in contours:
        adjusted = []
        centre = sum(p for p, _ in contour) / len(contour)
        for i, (point, segment) in enumerate(contour):
            incoming = nearby_vector(contour, i, -1)
            outgoing = nearby_vector(contour, i, 1)
            tangent = unit(unit(-incoming) + unit(outgoing))
            normal = tangent * 1j
            # Preserve local corners by sharing movement with very short handles.
            dx = distance * normal.real * scales[0]
            dy = distance * normal.imag * scales[1]
            for x, y, radius, shift_x, shift_y in RELIEF.get(name, ()):
                taper = max(0, 1 - hypot(point.real - x, point.imag - y) / radius) ** 2
                dx += taper * mix * shift_x
                dy += taper * mix * shift_y
            if token:
                dx *= min(1, .35 + min(point.real - left, right - point.real) / 90)
            for x, y, radius in JOINS.get(name, ()):
                t = min(1, max(0, (hypot(point.real - x, point.imag - y) / radius - .32) / .68))
                ease = t * t * (3 - 2 * t)
                dx *= ease
                dy *= ease
            if name in {"guillemotleft", "guillemotright", ".notdef"}:
                if name.startswith("guillemot"):
                    dx += mix * (10 if centre.real > (left + right) / 2 else -10)
                elif centre.real > (left + right) / 2 and point.real > 380:
                    dx -= mix * 4
            if name == "uni0308":
                dx += mix * (5 if point.real > 0 else -5)
            if name in {"equal", "op.equal.equal.liga", "op.equal.equal.equal.liga"}:
                dy += mix * (4 if point.imag > 315 and centre.imag > 330 else -4 if centre.imag < 300 else 0)
            adjusted.append((point + complex(dx, dy), segment))
        moved.append(adjusted)

    # Reconcile the drawn alignment zones using a single affine correction in Y.
    all_y = [point.imag for contour in moved for point, _ in contour]
    low, high = min(all_y), max(all_y)
    if marks:
        lower, upper = bottom, top + (2 if weight == 700 else -2)
    elif name in {".notdef", "dottedCircle"} or bottom < 25 and top > 360:
        lower, upper = bottom, top
    else:
        lower, upper = low, high
    scale_y = (upper - lower) / (high - low)
    return [[(complex(otRound(point.real), otRound(lower + (point.imag - low) * scale_y)), segment)
             for point, segment in contour] for contour in moved]


def designspace(directory):
    doc = DesignSpaceDocument()
    doc.addAxis(AxisDescriptor(name="Weight", tag="wght", minimum=300, default=400, maximum=700))
    for weight in MASTERS:
        style = STYLES[weight]
        doc.addSource(SourceDescriptor(filename=f"Sumi-eMono-{style}.ufo", name=style,
                                       familyName=FAMILY, styleName=style, location={"Weight": weight}))
    for weight, style in STYLES.items():
        doc.addInstance(InstanceDescriptor(name=style, familyName=FAMILY, styleName=style,
                                           postScriptFontName=f"{PS}-{style}", location={"Weight": weight}))
    doc.write(directory / "Sumi-eMono.designspace")


def weight_anchors(name, glif, weight):
    if weight == 400:
        return
    for anchor in glif.findall("anchor"):
        if anchor.get("name") != "top":
            continue
        if name in COMBINING:
            delta = -4 if weight == 300 else 7
        elif name in {"e", "a", "o", "u", "n", "i.dotless", "i", "j", "j.dotless"}:
            delta = -4 if weight == 300 else 4
        else:
            delta = 0
        anchor.set("y", str(float(anchor.get("y")) + delta) if delta else anchor.get("y"))


def update_components(documents, original):
    for name, glif in documents.items():
        comps = glif.findall("./outline/component")
        if len(comps) != 2 or comps[1].get("base") not in COMBINING:
            continue
        base = comps[0].get("base")
        before = original[base].find("anchor[@name='top']")
        after = documents[base].find("anchor[@name='top']")
        if before is not None and after is not None:
            delta = float(after.get("y")) - float(before.get("y"))
            if delta:
                comps[1].set("yOffset", str(float(comps[1].get("yOffset", "0")) + delta))
            mark = comps[1].get("base")
            mark_old = original[mark].find("anchor[@name='top']")
            mark_new = documents[mark].find("anchor[@name='top']")
            top = glif.find("anchor[@name='top']")
            if top is not None and mark_old is not None and mark_new is not None:
                stack_delta = delta + float(mark_new.get("y")) - float(mark_old.get("y"))
                if stack_delta:
                    top.set("y", str(float(top.get("y")) + stack_delta))


def make_sources(directory, pilot):
    with TTFont(FONT) as font, UFOReader(MASTER) as reader:
        glyphs = reader.getGlyphSet()
        order = font.getGlyphOrder()
        originals = {name: ET.fromstring(glyphs.getGLIF(name)) for name in order}
        tokens = {name: token for token, name in reader.readLib()[LIGATURE_KEY].items()}
        active = set(order)
        if pilot:
            active = {font.getBestCmap()[ord(char)] for char in PILOT}
            active.update(name for name, token in tokens.items() if token in PILOT_LIGATURES)
            for name in tuple(active):
                active.update(c.get("base") for c in originals[name].findall("./outline/component"))
        glyf = font["glyf"]
        contours = {name: contour_points(glyf[name], glyf) for name in order if glyf[name].numberOfContours > 0}
        for weight in MASTERS:
            style = STYLES[weight]
            target = directory / f"Sumi-eMono-{style}.ufo"
            target_glyphs = target / "glyphs"
            target_glyphs.mkdir(parents=True, exist_ok=True)
            for filename in ("lib.plist", "layercontents.plist", "metainfo.plist", "features.fea"):
                (target / filename).write_bytes((MASTER / filename).read_bytes())
            (target_glyphs / "contents.plist").write_bytes((MASTER / "glyphs/contents.plist").read_bytes())
            info = plistlib.loads((MASTER / "fontinfo.plist").read_bytes())
            info.update(familyName=FAMILY, styleName=style, openTypeOS2WeightClass=weight,
                        versionMinor=6, openTypeNameVersion="Version 0.006 Experimental",
                        openTypeNameDescription="Sumi eMono 0.006 experimental upright weight study.",
                        openTypeNameUniqueID=f"{PS}-{style};0.006", postscriptFullName=f"{FAMILY} {style}",
                        postscriptFontName=f"{PS}-{style}")
            (target / "fontinfo.plist").write_bytes(plistlib.dumps(info))
            documents = {name: deepcopy(glif) for name, glif in originals.items()}
            for name, glif in documents.items():
                if name in active:
                    weight_anchors(name, glif, weight)
                if name not in contours:
                    continue
                outline = glif.find("outline")
                outline.clear()
                changed = deformation(name, contours[name], weight if name in active else 400, tokens.get(name))
                for contour in changed:
                    node = ET.SubElement(outline, "contour")
                    for point, segment in contour:
                        attrs = {"x": str(round(point.real)), "y": str(round(point.imag))}
                        if segment:
                            attrs["type"] = segment
                        ET.SubElement(node, "point", attrs)
            update_components(documents, originals)
            for name, glif in documents.items():
                ET.indent(glif, space="  ")
                (target_glyphs / glyphs.contents[name]).write_bytes(ET.tostring(glif, encoding="utf-8",
                                                                               xml_declaration=True) + b"\n")
    designspace(directory)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=Path, help="write the pilot to an isolated directory")
    parser.add_argument("--initialize", action="store_true", help="write the full draft once")
    args = parser.parse_args()
    if args.pilot:
        make_sources(args.pilot, pilot=True)
    elif args.initialize and not (SOURCE / "Sumi-eMono.designspace").exists():
        make_sources(SOURCE, pilot=False)
    else:
        parser.error("choose --pilot PATH or --initialize when no full source exists")
