# Copyright (c) 2026 kitasa-elburakku
# SPDX-License-Identifier: MIT
"""Specimens of Sumi-eMono 0.010, drawn from build/0.010 (`make specimens`).

Writes, in specimens/0.010/:

* cambios.svg: the redrawn and new glyphs of 0.010 in the five weights, and the
  dotted zero (cv01);
* ligaduras.svg: the 77 programming ligatures in Sumi-eMono (calt on) and the
  same sequences in Sumi-eMono NL, plus arrows next to punctuation.

Every mark, labels included, is an outline of the compiled fonts, shaped with
HarfBuzz: no other font is used. The labels are in Spanish, like the other
specimens. The output is plain SVG paths with fixed rounding, so the same
fonts give the same files. The sequences of ligaduras.svg are checked against
the ligature list of the masters.

    PYTHONPATH=scripts python -m specimens_010
"""
import plistlib

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
import uharfbuzz as hb

from build_font import ROOT

OFFICIAL = ROOT / "build/0.010"
OUTPUT = ROOT / "specimens/0.010"
WEIGHTS = (("Light", 300), ("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700))
CHANGED = ("0 Ø ø ∅   <=> |> <| ||> <||   ~~~~> <~~~~~~> ----> <======>",
           "Ș ș Ț ț ẞ ₴ ₱ ―   ⌘ ⌥ ⌃ ⇧ ⏎ ⎋ ⌫ ⌦ ␣ ⏻   ¡¿ x² H₂O 1/2")
LIGATURES = ("~> <~ <~> ~~> <~~ <~~> ~>> <<~ ~~>> <<~~",
             "~~~> ~~~~> ~~~~~> ~~~~~~> ~~~~~~~> <~~~ <~~~~ <~~~~~ <~~~~~~ <~~~~~~~",
             "<~~~> <~~~~> <~~~~~> <~~~~~~>",
             "-> <- --> <-- ---> <--- <-> <-->",
             "----> -----> ------> -------> <---- <----- <------ <-------",
             "<---> <----> <-----> <------>",
             "=> ==> ===> <== <=== <=> <==>",
             "====> =====> ======> =======> <==== <===== <====== <=======",
             "<===> <====> <=====> <======>",
             "|-> <-| |=> <=| >= <= != !==",
             "|> <| ||> <|| ... ::")
NEIGHBOURS = "x.->y  $a?->b  --->.  (->)  [<=>]  f(x) => x;  ========= (9: separados)"
INK, MUTED = "#111111", "#6b6b6b"


def number(value):
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


class Face:
    def __init__(self, path):
        self.font = TTFont(path)
        self.glyphs = self.font.getGlyphSet()
        self.order = self.font.getGlyphOrder()
        self.hb = hb.Font(hb.Face(hb.Blob(path.read_bytes())))

    def path(self, text, x, y, size, features=None):
        """SVG path data of ``text`` set at ``size`` px with its baseline at (x, y)."""
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(self.hb, buffer, features or {})
        scale, advance, commands = size / self.font["head"].unitsPerEm, 0, []
        for info, position in zip(buffer.glyph_infos, buffer.glyph_positions):
            if info.codepoint == 0:
                raise SystemExit(f"{text!r}: carácter sin glifo en {self.font.reader.file.name}")
            pen = SVGPathPen(self.glyphs, ntos=number)
            origin_x = x + (advance + position.x_offset) * scale
            origin_y = y - position.y_offset * scale
            self.glyphs[self.order[info.codepoint]].draw(TransformPen(pen, (scale, 0, 0, -scale, origin_x, origin_y)))
            if command := pen.getCommands():
                commands.append(command)
            advance += position.x_advance
        return " ".join(commands), advance * scale


def svg(width, height, paths):
    body = "\n".join(f'<path fill="{fill}" d="{d}"/>' for fill, d in paths if d)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">\n<rect width="{width}" height="{height}" fill="#ffffff"/>\n'
            f"{body}\n</svg>\n")


def changes():
    regular = Face(OFFICIAL / "static/Sumi-eMono-Regular.ttf")
    paths = [(INK, regular.path("Sumi-eMono 0.010 · glifos nuevos y redibujados", 24, 44, 22)[0])]
    y, width = 96, 0
    for style, weight in WEIGHTS:
        face = Face(OFFICIAL / f"static/Sumi-eMono-{style}.ttf")
        paths.append((MUTED, regular.path(f"{style} {weight}", 24, y, 14)[0]))
        for line in CHANGED:
            d, advance = face.path(line, 160, y, 26)
            paths.append((INK, d))
            width = max(width, 160 + advance)
            y += 40
        y += 16
    y += 20
    paths.append((MUTED, regular.path("cero con punto (cv01)", 24, y, 14)[0]))
    for index, (style, _) in enumerate(WEIGHTS):
        face = Face(OFFICIAL / f"static/Sumi-eMono-{style}.ttf")
        paths.append((INK, face.path("0", 260 + index * 72, y, 48, {"cv01": True})[0]))
    return svg(round(width + 24), y + 36, paths)


def ligatures():
    lib = plistlib.loads((ROOT / "sources/phase10/Sumi-eMono-Regular.ufo/lib.plist").read_bytes())
    listed = [sequence for line in LIGATURES for sequence in line.split()]
    if sorted(listed) != sorted(lib["com.sumiEmono.ligatures"]) or len(listed) != 77:
        raise SystemExit("LIGATURES no coincide con com.sumiEmono.ligatures de los maestros")
    normal = Face(OFFICIAL / "static/Sumi-eMono-Regular.ttf")
    nl = Face(OFFICIAL / "nl/static/Sumi-eMonoNL-Regular.ttf")
    paths, y, width = [], 44, 0
    for face, title in ((normal, "Sumi-eMono · 77 ligaduras (calt)"), (nl, "Sumi-eMono NL · sin ligaduras")):
        paths.append((INK, normal.path(title, 24, y, 22)[0]))
        y += 44
        for line in (*LIGATURES, NEIGHBOURS):
            d, advance = face.path(line, 24, y, 22)
            paths.append((INK, d))
            width = max(width, 24 + advance)
            y += 34
        y += 30
    return svg(round(width + 24), y - 20, paths)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, content in (("cambios.svg", changes()), ("ligaduras.svg", ligatures())):
        (OUTPUT / name).write_text(content, "utf-8")
        print(f"specimens/0.010/{name}: {len(content)} bytes")


if __name__ == "__main__":
    main()
