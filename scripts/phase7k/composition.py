"""NFC/NFD composition audit of 0.007 experimental (7K, Greek tonos).

Three paths are compared for every precomposed character of the cmap:

A. HarfBuzz with the real font: NFC and NFD must shape alike (HarfBuzz
   recomposes NFD when the font maps the precomposed character).
B. Forced decomposed path: the same font with every precomposed character
   removed from the cmap, so the NFD sequence must be drawn by GSUB ccmp and
   GPOS mark/mkmk, as an engine that does not recompose would draw it. The
   shaped outlines are compared with the precomposed glyph (pathops XOR).
C. Raster: hb-view (cairo, HarfBuzz outlines, no hinting) of NFC with the real
   font and NFD with the forced font at 96 px, where one unit is ~0.1 px and a
   displaced mark shows; the score is the fraction of ink that differs, with
   the two canvases aligned (hb-view sizes the canvas from the ink). Cairo
   rounds each glyph origin to the pixel, so a mark placed by GPOS differs from
   a component by up to half a pixel: measured <= 0.02 for every correct
   composite, >= 0.41 for the 7J tonos capitals. Threshold 0.05.
   Pillow/FreeType is not used here: without bytecode FreeType autohints, and
   the autohinter treats a glyph that the forced cmap leaves unencoded
   differently (same glyph, different pixels), an artefact of the forced font.

Faces: the five statics and the variable font at representative positions.

    PYTHONPATH=scripts python -m phase7k.composition                  # build/phase7 (current, 7K.1)
    PYTHONPATH=scripts python -m phase7k.composition --baseline-7j    # frozen 7J binaries
    PYTHONPATH=scripts python -m phase7k.composition --baseline-7k    # frozen 7K binaries
"""
import argparse
from io import BytesIO
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unicodedata
from unicodedata import normalize

import pathops
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
import numpy as np
from PIL import Image
import uharfbuzz as hb

from build_font import ROOT
from phase7.build import OUTPUT, STYLES

DEST = ROOT / "build/phase7k"
VARIABLE_POSITIONS = (300, 350, 400, 437, 450, 500, 537, 550, 600, 650, 663, 700)
RASTER_PX = 96
RASTER_LIMIT = .05
SMALL_PX = {"9.25 pt": 12 + 1 / 3, "14 pt": 56 / 3}   # reported for the Greek composites only
# Precomposed characters whose NFD needs a combining mark outside the repertoire:
# only an engine that recomposes (HarfBuzz, path A) draws them from NFD.
# In 7K these were ∄ ∉ ≠ (U+0338); 7K.1 added U+0338 and ccmp composes them,
# so there is none. Audits of older binaries (--baseline-7j) still report them.
KNOWN_GAPS = {}
HISTORICAL_GAPS = {0x2204: "U+0338", 0x2209: "U+0338", 0x2260: "U+0338"}
GREEK_REPORTED = (0x0385, 0x0386, 0x0388, 0x0389, 0x038A, 0x038C, 0x038E, 0x038F)
# The tolerance of path B: interpolated weights may round a component offset
# and a GPOS anchor one unit apart (masters are exact).
ROUNDING = 1


def forced_bytes(path):
    with TTFont(path) as font:
        cmap = font.getBestCmap()
        pre = [c for c in cmap if normalize("NFD", chr(c)) != chr(c)]
        for table in font["cmap"].tables:
            if table.isUnicode():
                for code in pre:
                    table.cmap.pop(code, None)
        stream = BytesIO()
        font.save(stream)
        return stream.getvalue()


def precomposed(path):
    with TTFont(path) as font:
        return [c for c in sorted(font.getBestCmap()) if normalize("NFD", chr(c)) != chr(c)]


def text_for(code):
    char = chr(code)
    if unicodedata.category(char) == "Mn":
        char = "ι" + char  # a lone mark is compared on a base, as in tests/phase7
    return char


def shape(font, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {})
    return [(g.codepoint, p.x_advance, p.x_offset, p.y_offset) for g, p in zip(buf.glyph_infos, buf.glyph_positions)]


def outline(glyph_set, order, rows):
    path = pathops.Path()
    pen = path.getPen(glyphSet=glyph_set)
    x = 0
    for gid, advance, dx, dy in rows:
        glyph_set[order[gid]].draw(TransformPen(pen, (1, 0, 0, 1, x + dx, dy)))
        x += advance
    return path


def area(path):
    pen = AreaPen()
    path.draw(pen)
    return abs(pen.value)


class Face:
    def __init__(self, path, tmp, weight=None):
        self.path, self.weight = path, weight
        data = path.read_bytes()
        self.forced = forced_bytes(path)
        self.forced_path = Path(tmp) / f"forced-{path.name}"
        self.forced_path.write_bytes(self.forced)
        self.ttf = TTFont(path)
        self.order = self.ttf.getGlyphOrder()
        self.glyphs = self.ttf.getGlyphSet(location={"wght": weight} if weight else None)
        self.hb, self.hb_forced = hb.Font(hb.Face(data)), hb.Font(hb.Face(self.forced))
        if weight:
            self.hb.set_variations({"wght": weight})
            self.hb_forced.set_variations({"wght": weight})

    def render(self, text, px, forced=False):
        command = ["hb-view", f"--font-size={px}", "--margin=8", "-O", "png", "-o", "/dev/stdout",
                   str(self.forced_path if forced else self.path), text]
        if self.weight:
            command.insert(1, f"--variations=wght={self.weight}")
        png = subprocess.run(command, capture_output=True, check=True).stdout
        return np.asarray(Image.open(BytesIO(png)).convert("L"), dtype=np.int64)


def _pad(a, h, w, top):
    canvas = np.full((h, w), 255, dtype=np.int64)
    y = 0 if top else h - a.shape[0]
    canvas[y:y + a.shape[0], :a.shape[1]] = a
    return canvas


def raster_score(a, b):
    """Fraction of the ink that differs, with the canvases aligned at the top or bottom."""
    h, w = max(a.shape[0], b.shape[0]), max(a.shape[1], b.shape[1])
    ink = max(int((255 - a).sum()), 1)
    return min(int(np.abs(_pad(a, h, w, t) - _pad(b, h, w, t)).sum()) for t in (True, False)) / ink


def bounds_delta(a, b):
    if not a.bounds and not b.bounds:
        return 0
    return max(abs(p - q) for p, q in zip(a.bounds, b.bounds))


def audit_face(face, codes):
    result = {"A_igual": 0, "B_identico": 0, "B_redondeo": 0, "C_igual": 0, "C_max": 0.0, "fallos": [],
              "griego_px_pequeños": {}}
    cmap = face.ttf.getBestCmap()
    for code in codes:
        text = text_for(code)
        nfd = normalize("NFD", text)
        label = f"U+{code:04X} {chr(code)}"
        # A: recomposing engine.
        if shape(face.hb, text) == shape(face.hb, nfd):
            result["A_igual"] += 1
        else:
            result["fallos"].append({"carácter": label, "camino": "A", "detalle": "HarfBuzz NFC ≠ NFD"})
        # B: forced decomposed path against the precomposed outlines.
        reference = outline(face.glyphs, face.order, shape(face.hb, text))
        rows = shape(face.hb_forced, nfd)
        drawn = outline(face.glyphs, face.order, rows)
        xor = area(pathops.op(reference, drawn, pathops.PathOp.XOR))
        delta = bounds_delta(reference, drawn)
        glyphs = [face.order[r[0]] for r in rows]
        if xor == 0:
            result["B_identico"] += 1
        elif delta <= ROUNDING:
            result["B_redondeo"] += 1
        else:
            result["fallos"].append({"carácter": label, "camino": "B", "glifo": cmap.get(code),
                                     "descompuesto": glyphs, "area_xor": round(xor), "desvio_limites": round(delta)})
        # C: raster (hb-view, no hinting).
        score = raster_score(face.render(text, RASTER_PX), face.render(nfd, RASTER_PX, forced=True))
        result["C_max"] = max(result["C_max"], score) if score <= RASTER_LIMIT else result["C_max"]
        if score <= RASTER_LIMIT:
            result["C_igual"] += 1
        else:
            result["fallos"].append({"carácter": label, "camino": "C", "px": RASTER_PX, "fraccion": round(score, 3)})
        if code in GREEK_REPORTED:
            result["griego_px_pequeños"][label] = {
                size: round(raster_score(face.render(text, px), face.render(nfd, px, forced=True)), 3)
                for size, px in SMALL_PX.items()}
    return result


def faces(fonts, tmp):
    for weight, style in STYLES.items():
        yield f"{style} (estática)", Face(fonts / f"Sumi-eMono-{style}.ttf", tmp)
    for weight in VARIABLE_POSITIONS:
        yield f"Variable wght {weight}", Face(fonts / "Sumi-eMono-Variable.ttf", tmp, weight)


def audit(fonts, label):
    codes = precomposed(fonts / "Sumi-eMono-Regular.ttf")
    report = {"fuentes": label, "precompuestos": len(codes), "tolerancia_redondeo_unidades": ROUNDING,
              "raster": {"px": RASTER_PX, "umbral_fraccion": RASTER_LIMIT, "motor": "hb-view (cairo), sin hinting"},
              "caras": {}}
    with TemporaryDirectory() as tmp:
        for name, face in faces(fonts, tmp):
            report["caras"][name] = audit_face(face, codes)
            r = report["caras"][name]
            r["C_max"] = round(r["C_max"], 4)
            print(f"{label:>3} {name:<22} A {r['A_igual']}/{len(codes)}  B idéntico {r['B_identico']} "
                  f"+ redondeo {r['B_redondeo']}  C {r['C_igual']}/{len(codes)} (máx. correcto {r['C_max']})  "
                  f"fallos {len(r['fallos'])}")
    gaps = HISTORICAL_GAPS if label in ("7J", "7K") else KNOWN_GAPS
    known = {f"U+{c:04X} {chr(c)}": mark for c, mark in gaps.items()}
    failures = {f["carácter"] for r in report["caras"].values() for f in r["fallos"]}
    report["excepciones_documentadas"] = {
        c: f"la forma NFD usa {known[c]}, que no está en el repertorio: el camino B da .notdef" for c in sorted(failures & set(known))}
    report["caracteres_con_fallo"] = sorted(failures - set(known))
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fonts", type=Path, default=OUTPUT)
    parser.add_argument("--label", default="7K1")
    parser.add_argument("--baseline-7j", action="store_true",
                        help="audit the 7J binaries kept in build/phase7k/linea-base-7j")
    parser.add_argument("--baseline-7k", action="store_true",
                        help="audit the 7K binaries kept in build/phase7k1/linea-base-7k")
    args = parser.parse_args()
    baseline = args.baseline_7j or args.baseline_7k
    if baseline:
        import zipfile
        if args.baseline_7j:
            from phase7k.snapshot import ZIP
            args.label = "7J"
        else:
            from phase7k1.snapshot import ZIP
            args.label = "7K"
        with TemporaryDirectory() as tmp, zipfile.ZipFile(ZIP) as archive:
            for name in archive.namelist():
                if name.startswith("build/phase7/Sumi-eMono-") and name.endswith(".ttf"):
                    (Path(tmp) / Path(name).name).write_bytes(archive.read(name))
            report = audit(Path(tmp), args.label)
    else:
        report = audit(args.fonts, args.label)
    DEST.mkdir(parents=True, exist_ok=True)
    out = DEST / f"composicion-{args.label}.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{out.relative_to(ROOT)}: {len(report['caracteres_con_fallo'])} caracteres con fallo",
          *report["caracteres_con_fallo"])
    print("excepciones documentadas:", *report["excepciones_documentadas"])
    if baseline:
        return 0
    return 0 if not report["caracteres_con_fallo"] and not report["excepciones_documentadas"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
