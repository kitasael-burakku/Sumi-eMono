"""Regression gate for Sumi eMono 0.007 experimental (phase 7, Unicode expansion).

Run with PYTHONPATH=scripts:tests/phase7. The reference is the official 0.006
family in build/0.006: everything approved there must behave identically in
0.007, and every new character is checked against its manifest entry.
"""
from collections import Counter
from hashlib import sha256
from io import BytesIO
from itertools import product
from pathlib import Path
import re
from types import SimpleNamespace
import subprocess
import sys
from tempfile import TemporaryDirectory
import unicodedata
from unicodedata import normalize
import unittest

import pathops
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.ufoLib import UFOReader
from fontTools.varLib.instancer import OverlapMode, instantiateVariableFont
from PIL import ImageFont
import uharfbuzz as hb

from build_font import ROOT
from phase3.samples import ACCENTED, MARKS, OPERATORS, PUNCTUATION, WORDS
from phase4.catalog import CATALOGUE, CONFLICT_LINES, ligatures
from phase7 import manifest, outlines, repertoire, samples
from phase7.build import DESIGNSPACE, FAMILY, OUTPUT, STYLES, font_path
from phase7.extend import SOURCE, check_sources
from phase7.features import NEW_BOUNDARIES

REFERENCE = ROOT / "build/0.006"
OFFICIAL = {
    "variable/Sumi-eMono-Variable.ttf": "a5a75d4fe1fb5a484571ff92749ae3c3e61c2d176a3880722a419ac7b1d5454a",
    "static/Sumi-eMono-Regular.ttf": "6a0d6272b83c9b37effe74abd9a2a27b89135dadab191b9796cbaca1e2bcce96",
}
SWEEP = tuple(range(300, 701, 5))            # the 81 positions of phase 6
AUDIT = tuple(range(300, 701, 50))           # overlap audit (9 instances)
SIZES = (12, 12 + 1 / 3, 44 / 3, 56 / 3)     # 9, 9.25, 11 and 14 pt at 96 dpi
CHARACTERS, NEW, GLYPHS, APPROVED_GLYPHS = 1009, 874, 1056, 183
MARKS = 17  # 16 of 7J/7K + U+0338 (7K.1)
CELL = (0, 600, -240, 790)
# Documented exceptions to the cell (see docs/FASE-7-LIMITACIONES.md). The
# circumflex on capitals and on h reproduces the GPOS stacking of 0.006
# (A + U+0302 already reaches 791 there). ď no longer leaves the cell (7K.1):
# the RIGHT_OF_CELL exception was removed.
ABOVE_ASCENT = {"Acircumflex", "Ccircumflex", "Gcircumflex", "Hcircumflex", "hcircumflex", "Jcircumflex",
                "Ecircumflex", "Icircumflex", "Ocircumflex", "Scircumflex", "Ucircumflex", "Wcircumflex",
                "Ycircumflex"}
# Greek capitals with tonos: the precomposed glyph moves the base right (and
# scales Omega) to make room for the tonos. GPOS can only move the mark, so a
# ccmp ligature composes the decomposed sequence into the same glyph (7K).
SHIFTED_BASE = {"Epsilontonos", "Etatonos", "Iotatonos", "Omicrontonos", "Upsilontonos",
                "Omegatonos"}
# ď moves left as a whole in the heavy weights (7K.1, option A): offset of the
# d inside ď per static face; also composed from NFD by a ccmp ligature.
DCARON_SHIFT = {300: 0, 400: 0, 500: -15, 600: -30, 700: -45}
LIGATED = SHIFTED_BASE | {"dcaron"}
# Precomposed characters of the repertoire whose NFD uses U+0338 (7K.1).
OVERLAID = {0x2204: "uni2204", 0x2209: "notelement", 0x2260: "notequal"}


def path_of(weight):
    return font_path(STYLES[weight])


def reference_path(weight):
    return REFERENCE / "static" / f"Sumi-eMono-{STYLES[weight]}.ttf"


def hb_font(path, weight=None, data=None):
    font = hb.Font(hb.Face(data if data is not None else Path(path).read_bytes()))
    if weight is not None:
        font.set_variations({"wght": weight})
    return font


def shape(font, text, calt=True, **features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"calt": calt, **features})
    return tuple((g.codepoint, g.cluster, p.x_advance, p.y_advance, p.x_offset, p.y_offset)
                 for g, p in zip(buf.glyph_infos, buf.glyph_positions, strict=True))


def raster(face, text, **kwargs):
    mask, origin = face.getmask2(text, **kwargs)
    return mask.size, origin, bytes(mask)


def instance(font, weight):
    return instantiateVariableFont(font, {"wght": weight}, overlap=OverlapMode.KEEP_AND_DONT_SET_FLAGS)


def glyph_path(glyph_set, name):
    path = pathops.Path()
    glyph_set[name].draw(path.getPen(glyphSet=glyph_set))
    return path


def area(path):
    pen = AreaPen()
    path.draw(pen)
    return abs(pen.value)


def intervals(path, fixed, axis, start, stop):
    """Ink runs along a line: x fixed (axis='y') or y fixed (axis='x'), in units."""
    runs, begin, previous = [], None, None
    for v in range(start, stop):
        point = (fixed, v + .5) if axis == "y" else (v + .5, fixed)
        if path.contains(point):
            if begin is None:
                begin = v
            previous = v
        elif begin is not None:
            runs.append((begin, previous + 1))
            begin = None
    if begin is not None:
        runs.append((begin, previous + 1))
    return runs


class Fonts:
    """Opened once per test module."""
    statics = {}
    variable = None
    reference_variable = None
    regular = None

    @classmethod
    def load(cls):
        if cls.variable is None:
            cls.statics = {w: TTFont(path_of(w)) for w in STYLES}
            cls.variable = TTFont(font_path("Variable"))
            cls.reference_variable = TTFont(REFERENCE / "variable/Sumi-eMono-Variable.ttf")
            cls.regular = cls.statics[400]
        return cls


def setUpModule():
    Fonts.load()


class BaselineTests(unittest.TestCase):
    def test_official_006_untouched(self):
        for relative, digest in OFFICIAL.items():
            self.assertEqual(sha256((REFERENCE / relative).read_bytes()).hexdigest(), digest, relative)
        result = subprocess.run(["sha256sum", "-c", "build/0.006/SHA256SUMS"], cwd=ROOT, capture_output=True,
                                text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_experimental_paths_only(self):
        for path in (*(path_of(w) for w in STYLES), font_path("Variable")):
            self.assertTrue(path.resolve().is_relative_to(ROOT / "build/phase7"), path)
        self.assertEqual(SOURCE, ROOT / "sources/phase7")


class RepertoireTests(unittest.TestCase):
    def test_unicode_data_is_pinned(self):
        repertoire.check_unicode_version()
        self.assertEqual(unicodedata.unidata_version, repertoire.UNICODE_VERSION)

    def test_manifest_and_coverage_report_are_current(self):
        table, auxiliary, info = manifest.generate()
        self.assertEqual(manifest.manifest_csv(table), manifest.MANIFEST_CSV.read_text("utf-8"))
        self.assertEqual(manifest.coverage_markdown(table, auxiliary, info), manifest.COVERAGE.read_text("utf-8"))
        self.assertEqual(info["caracteres_totales"], CHARACTERS)
        self.assertEqual(info["caracteres_nuevos"], NEW)
        self.assertEqual(info["caracteres_aprobados_0006"], 135)
        self.assertEqual(info["glifos_totales"], GLYPHS)
        for row in table:
            self.assertEqual(set(row), set(manifest.FIELDS))
            if row["glifo"]:
                self.assertTrue(row["estrategia"] and row["wght"] and row["estado"], row)
                self.assertIn(row["avance"], (0, 600), row)
            else:
                self.assertTrue(row["motivo"], row)

    def test_cmap_matches_manifest_in_every_face(self):
        table, _, info = manifest.generate()
        wanted = {int(r["codigo"][2:], 16): r["glifo"] for r in table if r["glifo"]}
        for font in (*Fonts.statics.values(), Fonts.variable):
            self.assertEqual(font.getBestCmap(), wanted)
            self.assertEqual(len(font.getGlyphOrder()), GLYPHS)
        for block in info["bloques_parciales"]:
            self.assertNotIn(block, info["bloques_completos"])

    def test_no_reserved_control_private_or_surrogate(self):
        for codepoint in Fonts.regular.getBestCmap():
            category = unicodedata.category(chr(codepoint))
            self.assertNotIn(category, ("Cn", "Cc", "Co", "Cs"), hex(codepoint))
            self.assertFalse(0xE000 <= codepoint <= 0xF8FF or codepoint >= 0xF0000, hex(codepoint))

    def test_complete_blocks_are_complete(self):
        cmap = Fonts.regular.getBestCmap()
        table, _, info = manifest.generate()
        self.assertEqual(set(info["bloques_completos"]), {"Basic Latin", *repertoire.COMPLETE_BLOCKS.values()})
        groups = {"Zs": "espacios", "Cf": "formato", "Cc": "controles", "Cn": "reservados"}
        for block in info["bloques_completos"]:
            recount = Counter()
            for codepoint in repertoire.block_range(block):
                category = unicodedata.category(chr(codepoint))
                group = groups.get(category, "gráficos")
                recount[group] += 1
                if category in ("Cc", "Cn"):
                    self.assertNotIn(codepoint, cmap)
                else:  # graphic, space (Zs) and format (Cf) characters all need a glyph
                    self.assertNotIn(category, ("Co", "Cs", "Zl", "Zp"), f"{block} U+{codepoint:04X}")
                    self.assertIn(codepoint, cmap, f"{block} U+{codepoint:04X}")
            # The manifest separates the classes exactly as Unicode does.
            classes = info["clases_por_bloque"][block]
            self.assertEqual({g: v[0] for g, v in classes.items()}, dict(recount), block)
            for group, (total, with_glyph) in classes.items():
                self.assertEqual(with_glyph, 0 if group in ("controles", "reservados") else total, (block, group))
        states = {r["categoria"]: r["estado"] for r in table if not r["glifo"] and r["categoria"] in ("Cc", "Cn")}
        self.assertEqual(states, {"Cc": "sin glifo: control", "Cn": "sin glifo: reservado"})

    def test_semantics_of_invisible_and_empty_characters(self):
        glyphs = Fonts.regular.getGlyphSet()
        glyf = Fonts.regular["glyf"]
        cmap = Fonts.regular.getBestCmap()
        for codepoint in (0x0020, 0x00A0, 0x2800):  # spaces and the blank Braille pattern: no ink
            self.assertEqual(glyf[cmap[codepoint]].numberOfContours, 0, hex(codepoint))
            self.assertEqual(glyphs[cmap[codepoint]].width, 600)
        font = hb_font(path_of(400))
        for weight in STYLES:
            with self.subTest(weight=weight):
                font = hb_font(path_of(weight))
                # U+00AD is default-ignorable: invisible and without advance
                # inside a line; its glyph (a hyphen) is only for a line break.
                soft = shape(font, "a\u00ADb")
                self.assertEqual([row[2] for row in soft], [600, 0, 600])
                self.assertEqual(glyf[cmap[0xAD]].numberOfContours, -1)  # composite of the hyphen
                nbsp = shape(font, "a\u00A0b")
                self.assertEqual([row[2] for row in nbsp], [600, 600, 600])

    def test_samples_need_no_fallback(self):
        texts = (*samples.ALL, *WORDS, *OPERATORS, *PUNCTUATION)
        for weight, font in Fonts.statics.items():
            cmap = font.getBestCmap()
            missing = sorted({c for text in texts for c in text if ord(c) not in cmap})
            self.assertEqual(missing, [], weight)
            hb = hb_font(path_of(weight))
            for text in texts:
                self.assertNotIn(0, [row[0] for row in shape(hb, text)], (weight, text))

    def test_required_technical_repertoire(self):
        required = ("±∓×÷≠≈≡≤≥∝∞∴∵" "∑∏∫∬∮∂∇√∛∜" "∈∉∋⊂⊃⊆⊇∪∩∅∀∃¬∧∨" "∠⊥∥⌀°Ωµℓ" "€"
                    "←↑→↓↔↕↖↗↘↙⇐⇑⇒⇓⇔⇕↜↝" "✓✗✔✘•◦◉○●□■◇◆△▲▽▼" "ϑϕϖϵς")
        cmap = Fonts.regular.getBestCmap()
        self.assertEqual([c for c in required if ord(c) not in cmap], [])


class MetricsTests(unittest.TestCase):
    def test_protected_metrics_and_metadata(self):
        for weight, font in (*Fonts.statics.items(), (None, Fonts.variable)):
            with self.subTest(weight=weight):
                self.assertEqual(font["head"].unitsPerEm, 1000)
                self.assertEqual((font["hhea"].ascent, font["hhea"].descent, font["hhea"].lineGap), (790, -240, 0))
                os2 = font["OS/2"]
                self.assertEqual((os2.sxHeight, os2.sCapHeight), (470, 630))
                self.assertEqual((os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap), (790, -240, 0))
                # 7K.1: usWinAscent covers the highest glyph (ĥ, 803 in Bold); the line
                # metrics stay typographic (USE_TYPO_METRICS, as OpenType asks of variable fonts).
                self.assertEqual((os2.usWinAscent, os2.usWinDescent), (803, 240))
                self.assertTrue(os2.fsSelection & 1 << 7)
                self.assertEqual(font["post"].isFixedPitch, 1)
                self.assertEqual(font["post"].italicAngle, 0)
                self.assertAlmostEqual(font["head"].fontRevision, .007, places=4)
                name = font["name"]
                self.assertEqual(name.getDebugName(16), FAMILY)
                self.assertEqual(name.getDebugName(5), "Version 0.007 Experimental")
                if weight is not None:
                    self.assertEqual(name.getDebugName(17), STYLES[weight])
                    self.assertEqual(os2.usWeightClass, weight)
        axes = [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in Fonts.variable["fvar"].axes]
        self.assertEqual(axes, [("wght", 300, 400, 700)])
        self.assertEqual([i.coordinates["wght"] for i in Fonts.variable["fvar"].instances], list(STYLES))
        self.assertFalse({"avar", "MVAR", "VVAR", "MATH"} & set(Fonts.variable.keys()))

    def test_clipping_rectangle_covers_every_position_of_the_axis(self):
        """usWinAscent >= yMax and usWinDescent >= -yMin in the statics and the 81 positions (no MVAR)."""
        os2 = Fonts.variable["OS/2"]
        for weight, font in Fonts.statics.items():
            self.assertLessEqual(font["head"].yMax, font["OS/2"].usWinAscent, weight)
            self.assertLessEqual(-font["head"].yMin, font["OS/2"].usWinDescent, weight)
        from fontTools.pens.boundsPen import ControlBoundsPen
        order = Fonts.variable.getGlyphOrder()
        for weight in SWEEP[::2]:
            glyph_set = Fonts.variable.getGlyphSet(location={"wght": weight})
            for name in order:
                pen = ControlBoundsPen(glyph_set)
                glyph_set[name].draw(pen)
                if pen.bounds:
                    self.assertLessEqual(pen.bounds[3], os2.usWinAscent, (weight, name))
                    self.assertGreaterEqual(pen.bounds[1], -os2.usWinDescent, (weight, name))

    def test_advances_marks_and_ligatures(self):
        reference = TTFont(reference_path(400))
        self.addCleanup(reference.close)
        old = set(reference.getGlyphOrder())
        cmap = Fonts.regular.getBestCmap()
        marks = {name for code, name in cmap.items() if unicodedata.category(chr(code)) == "Mn"}
        gdef = Fonts.regular["GDEF"].table.GlyphClassDef.classDefs
        for weight, font in Fonts.statics.items():
            for name in font.getGlyphOrder():
                advance = font["hmtx"][name][0]
                if name in old:
                    self.assertEqual(advance, reference["hmtx"][name][0], (weight, name))
                elif name in marks or gdef.get(name) == 3:
                    self.assertEqual(advance, 0, (weight, name))
                else:
                    self.assertEqual(advance, 600, (weight, name))
        self.assertEqual(len(marks), MARKS)
        for name in marks:
            self.assertEqual(gdef.get(name), 3, name)

    def test_ink_stays_in_the_cell(self):
        reference = TTFont(reference_path(400))
        self.addCleanup(reference.close)
        old = set(reference.getGlyphOrder())
        for weight, font in Fonts.statics.items():
            glyf = font["glyf"]
            for name in font.getGlyphOrder():
                glyph = glyf[name]
                if name in old or not glyph.numberOfContours or font["hmtx"][name][0] != 600:
                    continue
                glyph.recalcBounds(glyf)
                label = (weight, name)
                self.assertGreaterEqual(glyph.xMin, CELL[0], label)
                self.assertLessEqual(glyph.xMax, CELL[1], label)
                self.assertGreaterEqual(glyph.yMin, CELL[2], label)
                if name not in ABOVE_ASCENT:
                    self.assertLessEqual(glyph.yMax, CELL[3], label)
                else:
                    self.assertLessEqual(glyph.yMax, 805, label)


class ApprovedBehaviourTests(unittest.TestCase):
    def test_approved_glyphs_identical_in_every_face(self):
        for weight, font in Fonts.statics.items():
            with TTFont(reference_path(weight)) as reference:
                order = reference.getGlyphOrder()
                self.assertEqual(font.getGlyphOrder()[:len(order)], order)
                self.assertEqual(len(order), APPROVED_GLYPHS)
                new_cmap = font.getBestCmap()
                for code, name in reference.getBestCmap().items():
                    self.assertEqual(new_cmap[code], name)
                for name in order:
                    a, b = font["glyf"][name], reference["glyf"][name]
                    self.assertEqual(a.getCoordinates(font["glyf"])[0], b.getCoordinates(reference["glyf"])[0],
                                     (weight, name))
                    self.assertEqual(font["hmtx"][name], reference["hmtx"][name], (weight, name))

    def test_conflict_matrix_10609_pairs(self):
        self.assertEqual(len(CATALOGUE) ** 2, 10609)
        pairs = []
        for weight in STYLES:
            pairs.append((weight, hb_font(reference_path(weight)), hb_font(path_of(weight)),
                          hb_font(font_path("Variable"), weight)))
        for a, b in product(CATALOGUE, repeat=2):
            for text in (a + b, a + " " + b):
                for enabled in (True, False):
                    for weight, reference, static, variable in pairs:
                        wanted = shape(reference, text, enabled)
                        self.assertEqual(shape(static, text, enabled), wanted, (weight, text, enabled))
                        self.assertEqual(shape(variable, text, enabled), wanted, (weight, text, enabled))

    def test_regression_texts_shape_as_in_006(self):
        """0.006 texts shape identically; with the new code points hidden, so does 0.007 itself.

        A 0.006 text that uses a character new in 0.007 (î) now meets a
        precomposed glyph; hiding the new code points makes HarfBuzz decompose
        it as 0.006 did, and MarkTests proves each composite equals that path.
        """
        texts = (*WORDS, *OPERATORS, *PUNCTUATION, *CONFLICT_LINES, *ACCENTED,
                 *(normalize("NFD", c) for c in ACCENTED), "i\u0302 j\u0308 j\u0308\u0301")
        with TTFont(reference_path(400)) as reference_font:
            old_cmap = reference_font.getBestCmap()
        with TTFont(font_path("Variable")) as vf, BytesIO() as stream:
            for table in vf["cmap"].tables:
                if table.isUnicode():
                    for code in [c for c in table.cmap if c not in old_cmap]:
                        del table.cmap[code]
            vf.save(stream)
            hidden = stream.getvalue()
        compared = Counter()
        for weight in STYLES:
            reference = hb_font(reference_path(weight))
            restricted = hb_font(None, weight, data=hidden)
            for text in texts:
                wanted = shape(reference, text)
                self.assertEqual(shape(restricted, text), wanted, (weight, text))
                if all(ord(c) in old_cmap for c in normalize("NFC", text)):
                    for font in (hb_font(path_of(weight)), hb_font(font_path("Variable"), weight)):
                        self.assertEqual(shape(font, text), wanted, (weight, text))
                    compared["sin cambios"] += 1
                else:
                    compared["con precompuesto nuevo"] += 1
        self.assertGreater(compared["sin cambios"], compared["con precompuesto nuevo"])

    def test_ligature_count_and_new_operator_guards(self):
        mapping, boundaries = ligatures()
        self.assertEqual(len(mapping), 39)
        self.assertEqual(len(CATALOGUE) - len(mapping), 64)
        font = hb_font(path_of(400))
        cmap = Fonts.regular.getBestCmap()
        plain = {token: [Fonts.regular.getGlyphID(cmap[ord(c)]) for c in token] for token in mapping}
        letters = "aαΩ"
        for token in mapping:
            for guard in map(chr, NEW_BOUNDARIES):
                for text, offset in ((guard + token, 1), (token + guard, 0)):
                    glyphs = [row[0] for row in shape(font, text)]
                    # No partial ligature: the token keeps its own glyphs.
                    self.assertEqual(glyphs[offset:offset + len(token)], plain[token], text)
            for letter in letters:
                text = letter + token + letter
                ligated = [row[0] for row in shape(font, text)][1:-1]
                self.assertNotEqual(ligated, plain[token], text)
                self.assertEqual([row[0] for row in shape(font, text, calt=False)][1:-1], plain[token])
                self.assertEqual(sum(row[2] for row in shape(font, text)), 600 * len(text))


class InterpolationTests(unittest.TestCase):
    def test_masters_are_compatible(self):
        doc = DesignSpaceDocument.fromfile(DESIGNSPACE)
        self.assertEqual([(a.tag, a.minimum, a.default, a.maximum) for a in doc.axes], [("wght", 300, 400, 700)])
        self.assertEqual(sorted(s.location["Weight"] for s in doc.sources), [300, 400, 700])
        readers = [UFOReader(s.path) for s in doc.sources]
        sets = [r.getGlyphSet() for r in readers]
        orders = [r.readLib()["public.glyphOrder"] for r in readers]
        self.assertTrue(orders[0] == orders[1] == orders[2])
        self.assertEqual(len(orders[0]), GLYPHS)
        from fontTools.pens.recordingPen import RecordingPointPen
        for name in orders[0]:
            shapes = []
            for glyph_set in sets:
                pen = RecordingPointPen()
                glyph = glyph_set[name]
                glyph.drawPoints(pen)
                structure = [(op, kwargs.get("segmentType"), args[0] if op == "addComponent" else None)
                             for op, args, kwargs in pen.value]
                data = SimpleNamespace()
                glyph_set.readGlyph(name, data)
                anchors = sorted(a["name"] for a in getattr(data, "anchors", []))
                shapes.append((structure, anchors, data.width, tuple(getattr(data, "unicodes", ()))))
            self.assertTrue(shapes[0] == shapes[1] == shapes[2], name)

    def test_sweep_of_81_positions(self):
        reference = Fonts.reference_variable
        regular = Fonts.regular
        order, cmap = regular.getGlyphOrder(), regular.getBestCmap()
        approved = reference.getGlyphOrder()
        from phase6.build import signature
        signatures = {n: signature(regular["glyf"][n]) for n in order}
        # Box drawing, block elements and Braille do not change with wght.
        invariant = {name for code, name in cmap.items() if 0x2500 <= code <= 0x259F or 0x2800 <= code <= 0x28FF}
        invariant_coords = {n: regular["glyf"][n].getCoordinates(regular["glyf"])[0] for n in invariant}
        self.assertEqual(len(SWEEP), 81)
        for weight in SWEEP:
            with instance(Fonts.variable, weight) as t, instance(reference, weight) as old:
                self.assertEqual(t.getGlyphOrder(), order)
                self.assertEqual(t.getBestCmap(), cmap)
                self.assertEqual((t["hhea"].ascent, t["hhea"].descent, t["OS/2"].sxHeight, t["OS/2"].sCapHeight),
                                 (790, -240, 470, 630))
                glyf = t["glyf"]
                for name in approved:
                    self.assertEqual(glyf[name].getCoordinates(glyf)[0],
                                     old["glyf"][name].getCoordinates(old["glyf"])[0], (weight, name))
                for name in order[len(approved):]:
                    label = (weight, name)
                    glyph = glyf[name]
                    self.assertEqual(signature(glyph), signatures[name], label)
                    self.assertEqual(t["hmtx"][name][0], regular["hmtx"][name][0], label)
                    if name in invariant:
                        self.assertEqual(glyph.getCoordinates(glyf)[0], invariant_coords[name], label)
                    if not glyph.numberOfContours or t["hmtx"][name][0] != 600:
                        continue
                    glyph.recalcBounds(glyf)
                    self.assertGreaterEqual(glyph.xMin, 0, label)
                    self.assertLessEqual(glyph.xMax, 600, label)
                    self.assertGreaterEqual(glyph.yMin, -240, label)
                    self.assertLessEqual(glyph.yMax, 805 if name in ABOVE_ASCENT else 790, label)

    def test_no_overlaps_or_self_intersections(self):
        report = {}
        for weight in STYLES:
            real, noise = outlines.split(outlines.audit(Fonts.statics[weight]))
            self.assertEqual(real, {}, STYLES[weight])
            report[weight] = noise
        for weight in AUDIT:
            real, _ = outlines.split(outlines.audit(instance(Fonts.variable, weight)))
            self.assertEqual(real, {}, weight)
        with TTFont(reference_path(400)) as reference:
            self.assertEqual(outlines.split(outlines.audit(reference))[0], {})

    def test_reproducible_sources_and_binaries(self):
        self.assertEqual(check_sources(), [])
        with TemporaryDirectory() as tmp:
            output = Path(tmp)
            subprocess.run([sys.executable, "-m", "phase7.build", "--output", output], check=True, cwd=ROOT,
                           capture_output=True, env={"PYTHONPATH": str(ROOT / "scripts")})
            built = sorted(p.relative_to(output) for p in output.rglob("*.ttf"))
            self.assertEqual(len(built), 9)
            for relative in built:
                self.assertEqual((output / relative).read_bytes(), (OUTPUT / relative).read_bytes(), relative)


class MarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cmap = Fonts.regular.getBestCmap()
        cls.precomposed = [c for c in sorted(cmap) if normalize("NFD", chr(c)) != chr(c)]
        with TTFont(font_path("Variable")) as vf, BytesIO() as stream:
            for table in vf["cmap"].tables:
                if table.isUnicode():
                    for code in cls.precomposed:
                        table.cmap.pop(code, None)
            vf.save(stream)
            cls.forced_data = stream.getvalue()

    def test_nfc_and_nfd_shape_and_raster_alike(self):
        self.assertEqual(len(self.precomposed), 190)
        for weight in STYLES:
            static = hb_font(path_of(weight))
            variable = hb_font(font_path("Variable"), weight)
            face = ImageFont.truetype(path_of(weight), SIZES[1], layout_engine=ImageFont.Layout.RAQM)
            for code in self.precomposed:
                char = chr(code)
                if unicodedata.category(char) == "Mn":
                    char = "\u03B9" + char  # a lone mark is compared on a base (U+0344 is excluded from NFC)
                nfd = normalize("NFD", char)
                self.assertEqual(shape(static, char), shape(static, nfd), (weight, hex(code)))
                self.assertEqual(shape(variable, char), shape(variable, nfd), (weight, hex(code)))
                self.assertEqual(raster(face, char), raster(face, nfd), (weight, hex(code)))

    def test_decomposed_sequences_match_precomposed_glyphs(self):
        """The GPOS path of a decomposed sequence draws the precomposed composite."""
        checked = Counter()
        for weight in STYLES:
            forced = hb_font(None, weight, data=self.forced_data)
            font = Fonts.statics[weight]
            glyf, cmap = font["glyf"], font.getBestCmap()
            for code in self.precomposed:
                name = cmap[code]
                glyph = glyf[name]
                nfd = normalize("NFD", chr(code))
                if not unicodedata.category(nfd[0]).startswith("L"):
                    continue  # spacing accents (΅): no base letter to attach to
                rows = shape(forced, nfd)
                self.assertNotIn(0, [r[0] for r in rows], (weight, name))
                if not glyph.isComposite():
                    checked["contornos propios"] += 1
                    continue
                components = glyph.components
                if name in LIGATED:
                    if name in SHIFTED_BASE:
                        self.assertNotEqual(components[0].x, 0, name)
                    else:
                        self.assertEqual(components[0].x, DCARON_SHIFT[weight], (weight, name))
                    # The forced path draws the precomposed glyph itself.
                    self.assertEqual(rows, ((font.getGlyphID(name), 0, 600, 0, 0, 0),), (weight, name))
                    checked["base desplazada"] += 1
                    continue
                self.assertEqual(len(rows), len(components), (weight, name))
                self.assertEqual(rows[0][0], font.getGlyphID(components[0].glyphName), (weight, name))
                self.assertEqual((components[0].x, components[0].y), (0, 0), name)
                # Masters are exact; interpolated weights may round a component
                # offset and a GPOS anchor one unit apart.
                tolerance = 0 if weight in (300, 400, 700) else 1
                for row, component in zip(rows[1:], components[1:]):
                    self.assertEqual(row[0], font.getGlyphID(component.glyphName), (weight, name))
                    self.assertEqual(row[2], 0, (weight, name))
                    self.assertLessEqual(abs(row[4] + 600 - component.x), tolerance, (weight, name))
                    self.assertLessEqual(abs(row[5] - component.y), tolerance, (weight, name))
                checked["compuestos"] += 1
        self.assertEqual(checked["base desplazada"], 5 * len(LIGATED))
        self.assertGreaterEqual(checked["compuestos"], 5 * 170)

    def test_forced_nfd_draws_the_precomposed_outline(self):
        """Without precomposed code points, NFD draws the precomposed outline (7K).

        Every precomposed character in the five statics and in intermediate
        positions of the axis; exact in the masters, one unit of rounding
        elsewhere. Since 7K.1 there is no exception: ∄ ∉ ≠ decompose with
        U+0338, which is in the repertoire, and ccmp composes them.
        """
        from phase7k import composition
        self.assertEqual(composition.KNOWN_GAPS, {})
        gaps = set(composition.KNOWN_GAPS)
        faces = [(path_of(w), None) for w in STYLES] + [(font_path("Variable"), w) for w in (350, 450, 537, 650)]
        for path, weight in faces:
            with TemporaryDirectory() as tmp:
                face = composition.Face(path, tmp, weight)
                for code in self.precomposed:
                    if code in gaps:
                        continue
                    text = composition.text_for(code)
                    reference = composition.outline(face.glyphs, face.order, composition.shape(face.hb, text))
                    drawn = composition.outline(face.glyphs, face.order,
                                                composition.shape(face.hb_forced, normalize("NFD", text)))
                    xor = composition.area(pathops.op(reference, drawn, pathops.PathOp.XOR))
                    label = (path.name, weight, f"U+{code:04X}")
                    if weight is None:
                        self.assertEqual(xor, 0, label)
                    else:
                        self.assertLessEqual(composition.bounds_delta(reference, drawn), 1, label)

    def test_contextual_mark_forms(self):
        forced = hb_font(None, 400, data=self.forced_data)
        font = Fonts.regular
        gid = font.getGlyphID
        cases = {
            "d\u030C": ("dcaron",), "l\u030C": ("l", "caroncomb.alt"),
            "t\u030C": ("t", "caroncomb.alt"), "L\u030C": ("L", "caroncomb.alt"),
            "k\u0327": ("k", "uni0326"), "n\u0327": ("n", "uni0326"), "G\u0327": ("G", "uni0326"),
            "s\u0327": ("s", "uni0327"), "t\u0327": ("t", "uni0327"), "g\u0327": ("g", "uni0312"),
            "i\u0328\u0307": ("i.dotless", "uni0328", "uni0307"), "ι\u0301": ("iota", "tonoscomb"),
            "Α\u0301": ("Alpha", "tonos.case"), "ι\u0308\u0301": ("iota", "uni0344"),
            "Ε\u0301": ("Epsilontonos",), "Η\u0301": ("Etatonos",), "Ι\u0301": ("Iotatonos",),
            "Ο\u0301": ("Omicrontonos",), "Υ\u0301": ("Upsilontonos",), "Ω\u0301": ("Omegatonos",),
            "\u00A8\u0301": ("dieresistonos",),
            # A mark after the composed capital still attaches to it.
            "Ε\u0301\u0304": ("Epsilontonos", "uni0304"),
            "d\u030C\u0301": ("dcaron", "acutecomb"),
            # U+0338 (7K.1): precomposed negations from NFD, the overlay elsewhere.
            "=\u0338": ("notequal",), "\u2208\u0338": ("notelement",), "\u2203\u0338": ("uni2204",),
            "<\u0338": ("less", "uni0338"), "A\u0338": ("A", "uni0338"),
        }
        for text, names in cases.items():
            glyphs = [row[0] for row in shape(forced, text)]
            self.assertEqual(glyphs, [gid(n) for n in names], text)
        # Stacked marks keep rising (mkmk) in every weight.
        for weight in STYLES:
            v = hb_font(None, weight, data=self.forced_data)
            stacked = shape(v, "a\u0304\u0301")
            self.assertEqual(len(stacked), 3)
            self.assertGreater(stacked[2][5], shape(v, "a\u0304\u0301", mkmk=0)[2][5])

    def test_anchors_exist_in_the_three_masters(self):
        doc = DesignSpaceDocument.fromfile(DESIGNSPACE)
        features = (Path(doc.sources[0].path) / "features.fea").read_text("utf-8")
        # Single glyphs only: the overlay rule uses the class @OverlayBases (7K.1),
        # whose anchor is the same fixed point for every 600-unit base.
        bases = set(re.findall(r"pos base ([^@\s]\S*) <anchor", features))
        classes = set(re.findall(r"@Marks_(\w+)", features))
        self.assertGreater(len(bases), 40)
        for source in doc.sources:
            reader = UFOReader(source.path)
            glyph_set = reader.getGlyphSet()
            for name in bases:
                data = SimpleNamespace()
                glyph_set.readGlyph(name, data)
                anchors = {a["name"] for a in getattr(data, "anchors", [])}
                self.assertTrue(anchors & classes, (source.styleName, name))


class GeometricTests(unittest.TestCase):
    """Box drawing, block elements and Braille: checked against their Unicode names."""

    LIGHT, HEAVY = 40, 80  # half widths
    CX, CY = 300, 275

    def setUp(self):
        self.glyph_sets = {w: f.getGlyphSet() for w, f in Fonts.statics.items()}
        self.cmap = Fonts.regular.getBestCmap()

    def path(self, weight, code):
        return glyph_path(self.glyph_sets[weight], self.cmap[code])

    @staticmethod
    def arms(name):
        """{direction: weight} for the plain line glyphs, from the Unicode name."""
        words = name.replace("BOX DRAWINGS ", "").replace("SINGLE", "LIGHT").split(" AND ")
        weights = ("LIGHT", "HEAVY", "DOUBLE")
        leading = words[0].split()[0] if words[0].split()[0] in weights else None
        expand = {"HORIZONTAL": ("LEFT", "RIGHT"), "VERTICAL": ("UP", "DOWN")}
        parts = []
        for part in words:
            tokens = part.split()
            weight = next((t for t in tokens if t in weights), None)
            directions = [d for t in tokens if t not in weights for d in expand.get(t, (t,))]
            parts.append([weight, directions])
        for i, part in enumerate(parts):
            if part[0] is None:
                part[0] = leading or next(p[0] for p in parts[i + 1:] if p[0])
        return {d: w for w, ds in parts for d in ds}

    def expected_runs(self, weight):
        if weight == "LIGHT":
            return [(-self.LIGHT, self.LIGHT)]
        if weight == "HEAVY":
            return [(-self.HEAVY, self.HEAVY)]
        return [(-120, -40), (40, 120)]  # double: two light strokes 80 apart

    def test_box_drawing_continuity_at_the_cell_edges(self):
        for code in range(0x2500, 0x2580):
            name = unicodedata.name(chr(code))
            if any(w in name for w in ("DASH", "ARC", "DIAGONAL")):
                continue
            arms = self.arms(name)
            for weight in (300, 400, 700):
                path = self.path(weight, code)
                edges = {
                    "LEFT": intervals(path, .5, "y", -240, 790), "RIGHT": intervals(path, 599.5, "y", -240, 790),
                    "DOWN": intervals(path, -239.5, "x", 0, 600), "UP": intervals(path, 789.5, "x", 0, 600),
                }
                for side, runs in edges.items():
                    centre = self.CY if side in ("LEFT", "RIGHT") else self.CX
                    wanted = [(centre + a, centre + b) for a, b in self.expected_runs(arms[side])] \
                        if side in arms else []
                    self.assertEqual(runs, wanted, (hex(code), name, weight, side))

    def test_arcs_diagonals_and_dashes(self):
        for code, sides in ((0x256D, ("RIGHT", "DOWN")), (0x256E, ("LEFT", "DOWN")), (0x256F, ("LEFT", "UP")),
                            (0x2570, ("RIGHT", "UP"))):
            path = self.path(400, code)
            self.assertEqual(intervals(path, 599.5, "y", -240, 790) != [], "RIGHT" in sides, hex(code))
            self.assertEqual(intervals(path, .5, "y", -240, 790) != [], "LEFT" in sides, hex(code))
            if "RIGHT" in sides:
                self.assertEqual(intervals(path, 599.5, "y", -240, 790), [(235, 315)])
            if "DOWN" in sides:
                self.assertEqual(intervals(path, -239.5, "x", 0, 600), [(260, 340)])
        for code, corners in ((0x2571, ((2, -238), (598, 788))), (0x2572, ((2, 788), (598, -238))),
                              (0x2573, ((2, -238), (598, 788), (2, 788), (598, -238)))):
            path = self.path(400, code)
            for corner in corners:
                self.assertTrue(path.contains(corner), (hex(code), corner))
        dashes = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}
        for code in range(0x2500, 0x2580):
            name = unicodedata.name(chr(code))
            if "DASH" not in name:
                continue
            count = next(n for w, n in dashes.items() if f" {w} DASH" in name)
            vertical = name.endswith("VERTICAL")
            for weight in (300, 700):
                path = self.path(weight, code)
                runs = intervals(path, 300, "y", -240, 790) if vertical else intervals(path, 275, "x", 0, 600)
                self.assertEqual(len(runs), count, name)
                start, stop = (-240, 790) if vertical else (0, 600)
                lengths = {b - a for a, b in runs}
                self.assertLessEqual(max(lengths) - min(lengths), 2, name)
                inner = [runs[i + 1][0] - runs[i][1] for i in range(count - 1)]
                ends = runs[0][0] - start + stop - runs[-1][1]
                self.assertLessEqual(abs(ends - inner[0]), 2, name)  # periodic across cells

    def test_line_weights_stay_distinct_in_every_weight(self):
        for weight in SWEEP[::10]:
            with instance(Fonts.variable, weight) as t:
                glyph_set = t.getGlyphSet()
                light = intervals(glyph_path(glyph_set, "uni2500"), 300, "y", -240, 790)
                heavy = intervals(glyph_path(glyph_set, "uni2501"), 300, "y", -240, 790)
                double = intervals(glyph_path(glyph_set, "uni2550"), 300, "y", -240, 790)
                self.assertEqual(light, [(235, 315)], weight)
                self.assertEqual(heavy, [(195, 355)], weight)
                self.assertEqual(double, [(155, 235), (315, 395)], weight)

    def test_block_elements(self):
        cell = 600 * 1030
        for weight in STYLES:
            ratio = {code: area(self.path(weight, code)) / cell for code in range(0x2580, 0x25A0)}
            self.assertAlmostEqual(ratio[0x2588], 1.0, places=6)
            for k, code in enumerate(range(0x2581, 0x2588), start=1):  # lower k/8
                self.assertAlmostEqual(ratio[code], k / 8, delta=.002, msg=hex(code))
                path = self.path(weight, code)
                self.assertEqual(intervals(path, 300, "y", -240, 790), [(-240, -240 + int(1030 * k / 8 + .5))])
            for k, code in zip(range(7, 0, -1), range(0x2589, 0x2590)):  # left k/8
                self.assertAlmostEqual(ratio[code], k / 8, delta=.002, msg=hex(code))
                self.assertEqual(intervals(self.path(weight, code), 275, "x", 0, 600), [(0, 75 * k)])
            halves = {0x2580: (0, 600, 275, 790), 0x258C: (0, 300, -240, 790), 0x2590: (300, 600, -240, 790),
                      0x2594: (0, 600, 661, 790), 0x2595: (525, 600, -240, 790)}
            for code, (x0, x1, y0, y1) in halves.items():
                path = self.path(weight, code)
                self.assertAlmostEqual(area(path), (x1 - x0) * (y1 - y0), delta=1, msg=hex(code))
                self.assertTrue(path.contains(((x0 + x1) / 2, (y0 + y1) / 2)), hex(code))
            for code, wanted in ((0x2591, .25), (0x2592, .5), (0x2593, .75)):
                self.assertAlmostEqual(ratio[code], wanted, delta=.01, msg=hex(code))
            centres = {"UPPER LEFT": (150, 532), "UPPER RIGHT": (450, 532), "LOWER LEFT": (150, 18),
                       "LOWER RIGHT": (450, 18)}
            for code in range(0x2596, 0x25A0):
                name = unicodedata.name(chr(code)).replace("QUADRANT ", "")
                path = self.path(weight, code)
                for quadrant, point in centres.items():
                    self.assertEqual(path.contains(point), quadrant in name, (hex(code), quadrant))

    def test_all_256_braille_patterns(self):
        # Standard numbering: dots 1 2 3 7 down the left column, 4 5 6 8 down the right.
        position = {1: (0, 0), 2: (0, 1), 3: (0, 2), 7: (0, 3), 4: (1, 0), 5: (1, 1), 6: (1, 2), 8: (1, 3)}
        for weight in STYLES:
            glyph_set = self.glyph_sets[weight]
            glyf = Fonts.statics[weight]["glyf"]
            for code in range(0x2800, 0x2900):
                bits = code - 0x2800
                dots = {d for d in range(1, 9) if bits >> (d - 1) & 1}
                name = self.cmap[code]
                self.assertEqual(Fonts.statics[weight]["hmtx"][name][0], 600)
                glyph = glyf[name]
                self.assertEqual(max(glyph.numberOfContours, 0), len(dots), (weight, hex(code)))
                if not dots:
                    continue
                coords, ends, _ = glyph.getCoordinates(glyf)
                centres, start = [], 0
                for end in ends:
                    points = coords[start:end + 1]
                    xs, ys = [p[0] for p in points], [p[1] for p in points]
                    centres.append(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))
                    start = end + 1
                found = {(int(x > 300), 3 - min(3, int((y + 240) / (1030 / 4)))) for x, y in centres}
                self.assertEqual(found, {position[d] for d in dots}, (weight, hex(code)))


class AmbiguityTests(unittest.TestCase):
    def test_greek_and_latin_look_alikes_stay_distinct(self):
        cmap = Fonts.regular.getBestCmap()
        for weight in STYLES:
            glyph_set = Fonts.statics[weight].getGlyphSet()
            face = ImageFont.truetype(path_of(weight), 24, layout_engine=ImageFont.Layout.RAQM)
            for latin, greek in samples.CONFUSABLE:
                a, b = cmap[ord(latin)], cmap[ord(greek)]
                self.assertNotEqual(a, b, (latin, greek))
                pa, pb = glyph_path(glyph_set, a), glyph_path(glyph_set, b)
                difference = area(pathops.op(pa, pb, pathops.PathOp.XOR))
                # o/σ (tail) and p/ρ (open stem) are the closest pairs: about 0.19-0.2.
                self.assertGreater(difference, .15 * min(area(pa), area(pb)), (weight, latin, greek))
                self.assertNotEqual(raster(face, latin), raster(face, greek), (weight, latin, greek))

    def test_digits_letters_and_symbols_stay_distinct(self):
        cmap = Fonts.regular.getBestCmap()
        groups = ("0OΟØ∅⌀", "1lI|ı", "×xχ", "µμu", "-–—−", "'’′", "\"″", "<‹", ">›❯", "∆Δ", "·⋅•")
        identical = {("O", "Ο"), ("Δ", "∆"), ("·", "⋅"), ("µ", "μ")}  # canonical or compatibility twins
        glyph_set = Fonts.regular.getGlyphSet()
        for group in groups:
            for a, b in product(group, repeat=2):
                if a >= b or (a, b) in identical or (b, a) in identical:
                    continue
                pa, pb = glyph_path(glyph_set, cmap[ord(a)]), glyph_path(glyph_set, cmap[ord(b)])
                self.assertGreater(area(pathops.op(pa, pb, pathops.PathOp.XOR)), 500, (a, b))


def baseline_7k(directory):
    """The 7K binaries of the frozen snapshot (build/phase7k1/linea-base-7k)."""
    import zipfile
    from phase7k1.snapshot import ZIP
    paths = {}
    with zipfile.ZipFile(ZIP) as archive:
        for style in (*STYLES.values(), "Variable"):
            target = Path(directory) / f"Sumi-eMono-{style}.ttf"
            target.write_bytes(archive.read(f"build/phase7/Sumi-eMono-{style}.ttf"))
            paths[style] = target
    return paths


class CorrectionTests(unittest.TestCase):
    """7K.1: ď moved in the heavy weights; nothing else changes against 7K."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        cls.old = {s: TTFont(p) for s, p in baseline_7k(cls.tmp.name).items()}

    @classmethod
    def tearDownClass(cls):
        for font in cls.old.values():
            font.close()
        cls.tmp.cleanup()

    def test_dcaron_keeps_its_drawing_and_moves_as_a_whole(self):
        for weight, style in STYLES.items():
            new, old = Fonts.statics[weight], self.old[style]
            a, b = new["glyf"]["dcaron"], old["glyf"]["dcaron"]
            self.assertEqual([c.glyphName for c in a.components], [c.glyphName for c in b.components])
            for c, d in zip(a.components, b.components):
                self.assertEqual((c.x - d.x, c.y - d.y), (DCARON_SHIFT[weight], 0), (style, c.glyphName))
            # The d and the vertical caron themselves are untouched.
            for name in ("d", "caroncomb.alt"):
                self.assertEqual(new["glyf"][name].getCoordinates(new["glyf"])[0],
                                 old["glyf"][name].getCoordinates(old["glyf"])[0], (style, name))
            a.recalcBounds(new["glyf"])
            self.assertGreaterEqual(a.xMin, 0, style)
            self.assertLessEqual(a.xMax, 600, style)

    def test_dcaron_follows_the_masters_along_the_axis(self):
        """Light-Regular unchanged; from Regular to Bold the shift interpolates to -45."""
        new, old = Fonts.variable, self.old["Variable"]
        for weight in SWEEP:
            a = new.getGlyphSet(location={"wght": weight})
            b = old.getGlyphSet(location={"wght": weight})
            pa, pb = glyph_path(a, "dcaron"), glyph_path(b, "dcaron")
            expected = -45 * max(0, weight - 400) / 300
            self.assertLessEqual(abs((pa.bounds[0] - pb.bounds[0]) - expected), 1, weight)
            self.assertLessEqual(abs((pa.bounds[2] - pb.bounds[2]) - expected), 1, weight)
            self.assertLessEqual(pa.bounds[2], 600, weight)
            self.assertGreaterEqual(pa.bounds[0], 0, weight)

    def test_dcaron_does_not_collide_with_its_neighbours(self):
        """Vector contact of ď with every inked spacing glyph of the cmap on its right and left."""
        for weight in STYLES:
            font = Fonts.statics[weight]
            glyph_set, cmap = font.getGlyphSet(), font.getBestCmap()
            own = glyph_path(glyph_set, "dcaron")
            for code, name in cmap.items():
                if unicodedata.category(chr(code)) == "Mn" or font["hmtx"][name][0] != 600:
                    continue
                if font["glyf"][name].numberOfContours == 0:
                    continue
                other = glyph_path(glyph_set, name)
                for dx in (600, -600):
                    moved = pathops.Path()
                    other.draw(TransformPen(moved.getPen(), (1, 0, 0, 1, dx, 0)))
                    overlap = area(pathops.op(own, moved, pathops.PathOp.INTERSECTION))
                    self.assertEqual(overlap, 0, (STYLES[weight], chr(code), dx))

    def test_only_the_authorised_glyphs_changed(self):
        """Against 7K: same glyphs and outlines except ď; U+0338 appended at the end."""
        for weight, style in STYLES.items():
            new, old = Fonts.statics[weight], self.old[style]
            order = old.getGlyphOrder()
            self.assertEqual(new.getGlyphOrder(), order + ["uni0338"])
            new_cmap = new.getBestCmap()
            self.assertEqual({c: n for c, n in new_cmap.items() if c != 0x0338}, old.getBestCmap())
            for name in order:
                a, b = new["glyf"][name], old["glyf"][name]
                if name == "dcaron":
                    continue
                if a.isComposite():
                    self.assertEqual([(c.glyphName, c.x, c.y) for c in a.components],
                                     [(c.glyphName, c.x, c.y) for c in b.components], (style, name))
                else:
                    self.assertEqual(a.getCoordinates(new["glyf"])[0], b.getCoordinates(old["glyf"])[0],
                                     (style, name))
                self.assertEqual(new["hmtx"][name][0], old["hmtx"][name][0], (style, name))


class OverlayTests(unittest.TestCase):
    """U+0338 COMBINING LONG SOLIDUS OVERLAY (7K.1)."""

    # Bases without a precomposed negation in the font (= ∈ ∃ recompose to ≠ ∉ ∄).
    BASES = "A x 0 < > ≤ ⊂ ∋ → ∥ ≡ ď Ω"

    def test_is_a_real_combining_mark(self):
        for weight, font in (*Fonts.statics.items(), (None, Fonts.variable)):
            cmap = font.getBestCmap()
            self.assertEqual(cmap[0x0338], "uni0338", weight)
            self.assertEqual(font["hmtx"]["uni0338"][0], 0, weight)
            self.assertEqual(font["GDEF"].table.GlyphClassDef.classDefs["uni0338"], 3, weight)
            self.assertEqual(unicodedata.category("\u0338"), "Mn")
            self.assertEqual(unicodedata.combining("\u0338"), 1)  # overlay class

    def test_overlay_sits_in_the_base_cell_on_the_axis(self):
        """Placed by GPOS with zero offset; identical without mark positioning."""
        for weight in STYLES:
            for font in (hb_font(path_of(weight)), hb_font(font_path("Variable"), weight)):
                for base in self.BASES.split():
                    text = base + "\u0338"
                    rows = shape(font, text)
                    self.assertEqual(rows[-1][0], Fonts.regular.getGlyphID("uni0338"), text)
                    self.assertEqual(rows[-1][2:], (0, 0, 0, 0), (weight, text))
                    self.assertEqual(shape(font, text, mark=False), rows, (weight, text))
                # Another mark between the base and the overlay does not move it.
                rows = shape(font, "a\u0301\u0338")
                self.assertEqual(rows[-1][2:], (0, 0, 0, 0), weight)
        for weight, font in Fonts.statics.items():
            path = glyph_path(font.getGlyphSet(), "uni0338")
            x0, y0, x1, y1 = path.bounds
            self.assertLessEqual(abs((x0 + x1) / 2 + 600 - 300), 6, weight)   # centre of the base cell
            self.assertLessEqual(abs((y0 + y1) / 2 - 313), 1, weight)         # mathematical axis
            self.assertGreaterEqual(x0, -600, weight)
            self.assertLessEqual(x1, 0, weight)
            self.assertGreaterEqual(y0, -240, weight)
            self.assertLessEqual(y1, 790, weight)

    def test_weight_follows_the_slash_of_notelement(self):
        """Stroke width = the slash of ∉ in every position of the axis, growing with wght."""
        previous = 0
        y = 585  # above the bowl of ∉ (520 + the Bold nib), below the end of both strokes
        centre = 178 + 252 * y / 626
        for weight in SWEEP[::4]:
            glyph_set = Fonts.variable.getGlyphSet(location={"wght": weight})
            mark = intervals(glyph_path(glyph_set, "uni0338"), y, "x", -600, 0)
            slash = [r for r in intervals(glyph_path(glyph_set, "notelement"), y, "x", 0, 600)
                     if r[0] <= centre <= r[1]]
            self.assertEqual(len(mark), 1, weight)
            self.assertEqual(len(slash), 1, weight)
            width, wanted = mark[0][1] - mark[0][0], slash[0][1] - slash[0][0]
            self.assertLessEqual(abs(width - wanted), 2, (weight, width, wanted))
            self.assertLessEqual(abs(mark[0][0] + 600 - slash[0][0]), 2, weight)  # same place, one cell left
            self.assertGreater(width, previous, weight)
            previous = width

    def test_canonical_equivalences_with_the_overlay(self):
        """Every character whose NFD is a covered base + U+0338.

        In the repertoire (∄ ∉ ≠): NFC and NFD shape and rasterise alike, and the
        forced decomposed path draws the precomposed glyph. Outside it (≮ ≯ ≰
        ...): not encoded, but HarfBuzz decomposes them and draws base + overlay
        without .notdef; no new code point is claimed.
        """
        import sys as _sys
        cmap = Fonts.regular.getBestCmap()
        inside, outside = {}, {}
        for code in range(_sys.maxunicode + 1):
            nfd = normalize("NFD", chr(code))
            if len(nfd) == 2 and nfd[1] == "\u0338" and ord(nfd[0]) in cmap:
                (inside if code in cmap else outside)[code] = nfd
        self.assertEqual({c: cmap[c] for c in inside}, OVERLAID)
        gid = Fonts.regular.getGlyphID
        with TTFont(font_path("Variable")) as vf, BytesIO() as stream:
            for table in vf["cmap"].tables:
                if table.isUnicode():
                    for code in OVERLAID:
                        table.cmap.pop(code, None)
            vf.save(stream)
            forced = stream.getvalue()
        for weight in STYLES:
            font = hb_font(path_of(weight))
            face = ImageFont.truetype(path_of(weight), SIZES[3], layout_engine=ImageFont.Layout.RAQM)
            forced_font = hb_font(None, weight, data=forced)
            for code, nfd in inside.items():
                char = chr(code)
                self.assertEqual(shape(font, char), shape(font, nfd), (weight, char))
                self.assertEqual(raster(face, char), raster(face, nfd), (weight, char))
                self.assertEqual([r[0] for r in shape(forced_font, nfd)], [gid(OVERLAID[code])], (weight, char))
            for code, nfd in outside.items():
                char = chr(code)
                rows = shape(font, char)
                self.assertEqual(rows, shape(font, nfd), (weight, char))
                self.assertEqual([r[0] for r in rows], [gid(cmap[ord(nfd[0])]), gid("uni0338")], (weight, char))
        self.assertGreater(len(outside), 10)

    def test_ligature_guards_see_the_overlay(self):
        """An operator ligature followed by U+0338 stays separate, like before any other mark."""
        font = hb_font(path_of(400))
        gid = Fonts.regular.getGlyphID
        for text, names in {"->\u0338": ("hyphen", "greater", "uni0338"),
                            "==\u0338": ("equal", "notequal"), "!=\u0338": ("exclam", "notequal")}.items():
            self.assertEqual([r[0] for r in shape(font, text)], [gid(n) for n in names], text)


if __name__ == "__main__":
    unittest.main()
