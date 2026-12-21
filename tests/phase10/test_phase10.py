"""Pruebas de la fase 10 (experimental). Ejecutar con PYTHONPATH=scripts:tests/phase10.

La referencia es la familia oficial 0.009 (``build/0.009``): todo lo aprobado
allí sigue igual en la experimental salvo lo que la autora autorizó cambiar
(variantes eliminadas, cero, ``∅``, ``<=>`` y tuberías, vecinos de las
ligaduras). Lo nuevo se comprueba contra el generador de fuentes.
"""
from functools import lru_cache
from itertools import product
import plistlib
import unicodedata
import unittest

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import OverlapMode, instantiateVariableFont
import uharfbuzz as hb

from phase4.catalog import CATALOGUE
from phase6.build import signature
from phase7 import outlines
from phase10 import zero
from phase10.arrows import long_arrows
from phase10.drawing import approved
from phase10.common import OFFICIAL_009, OUTPUT, SOURCE, STYLES, font_path
from phase10.extend import REMOVED, generate, phase10_glyphs
from phase10.features import ALWAYS, blocked
from phase10.raster import POINTS, cell, difference
from phase10.waves import long_waves

SWEEP = tuple(range(300, 701, 5))   # las 81 posiciones de las fases 6 y 7
AUDIT = tuple(range(300, 701, 50))
REPLACED, ADDED, NEW_LIGATURES, _ = phase10_glyphs()
NEW_CODEPOINTS = {code for glyphs, _ in ADDED.values() for code in glyphs[400].unicodes}
LIB = plistlib.loads((SOURCE / "Sumi-eMono-Regular.ufo/lib.plist").read_bytes())
LIGATURES = LIB["com.sumiEmono.ligatures"]
BOUNDARIES = LIB["com.sumiEmono.operatorBoundaries"]
GLYPH_TO_SEQUENCE = {glyph: sequence for sequence, glyph in LIGATURES.items()}

LIGATED = {
    # texto: celdas dibujadas con ligadura
    "--->": 4, "---->": 5, "-------->": 0, "------->": 8, "<--->": 5, "<------>": 8,
    "====>": 5, "<===>": 5, "<=======": 8, "--->.": 4, "--->:": 4, "--->?": 4,
    "$--->": 4, "(--->)": 4, "a ---> b": 4, "x--->y": 4, "--->;": 4,
    "~~~>": 4, "~~~~~~~>": 8, "<~~~": 4, "<~~~~~~~": 8, "<~~~>": 5, "<~~~~~~>": 8, "a ~~~> b": 4,
    "~~~>.": 4, "<=>": 3, "|>": 2, "<|": 2, "||>": 3, "<||": 3, "?->": 2, ".->": 2, "$a?->b": 2,
}
SEPARATE = ("!--->", "->->", "--->>", "<!---->", "->*", "====", "<<~~>", "~~~~~~~~>", "@->", "/->",
            "-->*", "#->", "&&->", "<--->>", "~~~>>", "<<~~~", "~~~>~", "<=>=", "|>>", "<<|")


def hb_font(path, weight=None):
    font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    if weight is not None:
        font.set_variations({"wght": weight})
    return font


@lru_cache
def static(style):
    return hb_font(font_path(style))


@lru_cache
def official(style):
    return hb_font(OFFICIAL_009 / f"Sumi-eMono-{style}.ttf")


@lru_cache
def variable(weight):
    return hb_font(font_path("Variable"), weight)


def shape(font, text, features=None):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    return [font.glyph_to_string(i.codepoint) for i in buf.glyph_infos], buf.glyph_positions


def names(font, text, features=None):
    return shape(font, text, features)[0]


def ligature_cells(text, style="Regular"):
    return sum(1 for n in names(static(style), text) if n == "operator.spacer" or n.endswith(".liga"))


class Fonts:
    statics, variable_font = {}, None

    @classmethod
    def load(cls):
        if not cls.statics:
            cls.statics = {w: TTFont(font_path(s)) for w, s in STYLES.items()}
            cls.variable_font = TTFont(font_path("Variable"))
        return cls


def setUpModule():
    Fonts.load()


class Sources(unittest.TestCase):
    def test_sources_match_generator(self):
        self.assertEqual(generate(check=True), [])

    def test_masters_are_compatible(self):
        for name, (glyphs, _) in {**REPLACED, **ADDED}.items():
            from phase10.drawing import signature as structure
            self.assertTrue(structure(glyphs[300]) == structure(glyphs[400]) == structure(glyphs[700]), name)

    def test_experimental_output_only(self):
        self.assertEqual(OUTPUT.name, "phase10")
        with TTFont(font_path("Regular")) as font:
            self.assertEqual(font["name"].getDebugName(16), "Sumi-eMono 010 Experimental")
            self.assertAlmostEqual(font["head"].fontRevision, .010, places=3)


class ApprovedGlyphs(unittest.TestCase):
    def test_approved_glyphs_untouched_in_every_static(self):
        for weight, style in STYLES.items():
            new = Fonts.statics[weight]
            with TTFont(OFFICIAL_009 / f"Sumi-eMono-{style}.ttf") as old:
                order = [n for n in old.getGlyphOrder() if n not in REMOVED]
                self.assertEqual(new.getGlyphOrder()[:len(order)], order, style)
                new_cmap, old_cmap = new.getBestCmap(), old.getBestCmap()
                self.assertEqual({cp: n for cp, n in new_cmap.items() if cp in old_cmap}, old_cmap, style)
                self.assertEqual(set(new_cmap) - set(old_cmap), NEW_CODEPOINTS, style)
                for name in order:
                    self.assertEqual(new["hmtx"][name][0], old["hmtx"][name][0], (style, name))
                    if name in REPLACED:
                        continue
                    self.assertEqual(new["hmtx"][name], old["hmtx"][name], (style, name))
                    a = new["glyf"][name].getCoordinates(new["glyf"])
                    b = old["glyf"][name].getCoordinates(old["glyf"])
                    self.assertEqual((list(a[0]), list(a[1])), (list(b[0]), list(b[1])), (style, name))

    def test_removed_variants_are_gone_and_were_unreachable(self):
        for font in Fonts.statics.values():
            self.assertFalse(set(REMOVED) & set(font.getGlyphOrder()))
        with TTFont(OFFICIAL_009 / "Sumi-eMono-Regular.ttf") as old:
            self.assertFalse(set(REMOVED) & set(old.getBestCmap().values()))
            gsub = old["GSUB"].table
            reachable = set()
            for lookup in gsub.LookupList.Lookup:
                for sub in lookup.SubTable:
                    for attr in ("mapping", "ligatures", "alternates"):
                        value = getattr(sub, attr, None)
                        if isinstance(value, dict):
                            reachable |= {str(v) for v in value.values()}
            self.assertFalse(set(REMOVED) & reachable)

    def test_advances_marks_and_new_glyphs(self):
        for weight, font in Fonts.statics.items():
            for name in font.getGlyphOrder():
                width = font["hmtx"][name][0]
                self.assertIn(width, (0, 600), (weight, name))
            for name in ADDED:
                self.assertEqual(font["hmtx"][name][0], 600, (weight, name))

    def test_variable_has_deltas_for_new_drawn_glyphs(self):
        gvar = Fonts.variable_font["gvar"].variations
        for name, (glyphs, _) in {**REPLACED, **ADDED}.items():
            if glyphs[300].contours != glyphs[400].contours or glyphs[700].contours != glyphs[400].contours:
                self.assertTrue(gvar.get(name), name)

    def test_ink_stays_in_the_cell(self):
        """Lo nuevo no sale de la celda (las ligaduras, a la izquierda, solo en su secuencia)."""
        for weight, font in Fonts.statics.items():
            glyf = font["glyf"]
            for name in {**REPLACED, **ADDED}:
                glyph = glyf[name]
                if not glyph.numberOfContours:
                    continue
                glyph.recalcBounds(glyf)
                cells = len(GLYPH_TO_SEQUENCE.get(name, "x"))
                self.assertGreaterEqual(glyph.xMin, -600 * (cells - 1), (weight, name))
                self.assertLessEqual(glyph.xMax, 600, (weight, name))
                self.assertGreaterEqual(glyph.yMin, -240, (weight, name))
                self.assertLessEqual(glyph.yMax, 790, (weight, name))

    def test_no_overlaps_or_self_intersections(self):
        for weight, font in Fonts.statics.items():
            real, _ = outlines.split(outlines.audit(font))
            self.assertEqual(real, {}, weight)
        for weight in AUDIT:
            with instance(weight) as font:
                real, _ = outlines.split(outlines.audit(font))
                self.assertEqual(real, {}, weight)


def instance(weight):
    return instantiateVariableFont(Fonts.variable_font, {"wght": weight},
                                   overlap=OverlapMode.KEEP_AND_DONT_SET_FLAGS)


class Ligatures(unittest.TestCase):
    def test_every_long_sequence_keeps_one_cell_per_character(self):
        for style in STYLES.values():
            for sequence, name, _, _ in (*long_arrows(), *long_waves()):
                glyphs, positions = shape(static(style), sequence)
                self.assertEqual(glyphs, ["operator.spacer"] * (len(sequence) - 1) + [name], (style, sequence))
                self.assertTrue(all(p.x_advance == 600 and p.x_offset == 0 for p in positions))

    def test_ligated_contexts(self):
        for text, cells in LIGATED.items():
            for style in ("Light", "Regular", "Bold"):
                self.assertEqual(ligature_cells(text, style), cells, (style, text))

    def test_separate_contexts(self):
        for text in SEPARATE:
            self.assertEqual(ligature_cells(text), 0, text)

    def test_nullsafe_and_dot_keep_their_sign(self):
        """``?->`` y ``.->``: el ``?`` y el ``.`` siguen siendo el glifo aprobado,
        en su celda, y la flecha no se acerca a ellos más que el guion suelto."""
        font = Fonts.statics[400]
        glyf = font["glyf"]
        arrow = glyf["hyphen_greater.liga"]
        arrow.recalcBounds(glyf)
        hyphen = glyf["hyphen"]
        hyphen.recalcBounds(glyf)
        for sign, glyph in (("?", "question"), (".", "period")):
            self.assertEqual(names(static("Regular"), sign + "->")[0], glyph)
            ink = glyf[glyph]
            ink.recalcBounds(glyf)
            plain_gap = 600 - ink.xMax + hyphen.xMin
            liga_gap = 600 - ink.xMax + (arrow.xMin + 600)
            self.assertGreaterEqual(liga_gap, 0.5 * plain_gap, sign)
            self.assertGreater(liga_gap, 60, sign)

    def test_catalogue_shapes_like_009(self):
        """Cada secuencia del catálogo de la fase 4, aislada, da los mismos glifos que en 0.009."""
        for style in ("Light", "Regular", "Bold"):
            for sequence in CATALOGUE:
                self.assertEqual(names(static(style), sequence), names(official(style), sequence),
                                 (style, sequence))

    def test_calt_off_restores_characters(self):
        for text in (*LIGATED, *SEPARATE, *LIGATURES):
            glyphs = names(static("Regular"), text, {"calt": False})
            self.assertFalse(any(n == "operator.spacer" or n.endswith(".liga") for n in glyphs), text)


def check_run(test, text, glyphs, label):
    """Invariantes de una conformación con calt: una celda por carácter y cada
    ligadura formada corresponde a su secuencia y respeta los vecinos."""
    test.assertEqual(len(glyphs), len(text), label)
    index = 0
    while index < len(glyphs):
        if glyphs[index] != "operator.spacer":
            if glyphs[index].endswith(".liga"):
                test.fail(f"ligadura sin espaciadores: {label}")
            index += 1
            continue
        end = index
        while glyphs[end] == "operator.spacer":
            end += 1
        sequence = GLYPH_TO_SEQUENCE.get(glyphs[end])
        test.assertIsNotNone(sequence, label)
        test.assertEqual(text[index:end + 1], sequence, label)
        corpus = set(CATALOGUE) | set(LIGATURES)
        left, right = blocked(sequence, BOUNDARIES, corpus)
        if index > 0:
            test.assertNotIn(text[index - 1], left, label)
        if end + 1 < len(text):
            test.assertNotIn(text[end + 1], right, label)
        index = end + 1


class ConflictMatrix(unittest.TestCase):
    """Matriz de conflictos ampliada: catálogo de la fase 4 + secuencias nuevas."""
    SEQUENCES = tuple(dict.fromkeys((*CATALOGUE, *NEW_LIGATURES)))

    def test_matrix_size(self):
        self.assertEqual(len(CATALOGUE), 103)
        self.assertEqual(len(self.SEQUENCES), 103 + 38)
        self.assertEqual(len(self.SEQUENCES) ** 2, 19881)

    def test_pairs_keep_cells_sequences_and_neighbours(self):
        fonts = [("Regular", static("Regular")), ("Light", static("Light")), ("Bold", static("Bold")),
                 ("var300", variable(300)), ("var700", variable(700))]
        cache = {}
        for a, b in product(self.SEQUENCES, repeat=2):
            for text in (a + b, a + " " + b):
                results = [names(font, text) for _, font in fonts]
                for (label, _), glyphs in zip(fonts, results):
                    self.assertEqual(glyphs, results[0], (label, text))
                check_run(self, text, results[0], text)
                if " " in text:
                    for part in (a, b):
                        cache.setdefault(part, names(static("Regular"), part))
                    self.assertEqual(results[0], cache[a] + ["space"] + cache[b], text)
                off = names(static("Regular"), text, {"calt": False})
                self.assertFalse(any(n == "operator.spacer" or n.endswith(".liga") for n in off), text)


class ZeroAndEmptySet(unittest.TestCase):
    def test_zero_has_no_protruding_diagonal(self):
        for weight, font in Fonts.statics.items():
            glyph = font["glyf"]["zero"]
            glyph.recalcBounds(font["glyf"])
            self.assertGreaterEqual(glyph.yMin, -10, weight)
            self.assertLessEqual(glyph.yMax, 640, weight)
            self.assertEqual(glyph.numberOfContours, 3, weight)

    def test_zero_ring_keeps_the_handwritten_outline(self):
        """Los puntos que quedan del exterior son los del cero de 0.009 (mismo orden)."""
        for weight in (300, 400, 700):
            old = approved(weight, "zero").contours[0]
            kept = [p for i, p in enumerate(old) if i not in zero.OUTER_DROP]
            new = REPLACED["zero"][0][weight].contours[0]
            self.assertEqual(sorted((round(x), round(y)) for x, y, _ in new),
                             sorted((round(x), round(y)) for x, y, _ in kept), weight)

    def test_diagonal_and_dot_clear_the_counter_along_the_axis(self):
        for weight in SWEEP[::4] + (700,):
            with instance(weight) as font:
                glyf = font["glyf"]
                coords, ends, flags = glyf["zero"].getCoordinates(glyf)
                contours = split(coords, ends, flags)
                counter = zero._flatten(contours[1])
                self.assertGreaterEqual(zero.gap(contours[2:], counter), 28, weight)
                coords, ends, flags = glyf["zero.dotted"].getCoordinates(glyf)
                contours = split(coords, ends, flags)
                self.assertGreaterEqual(zero.gap(contours[2:], zero._flatten(contours[1])), 20, weight)

    def test_zero_features(self):
        for feature in ("zero", "cv01"):
            self.assertEqual(names(static("Regular"), "10", {feature: True}), ["one", "zero.dotted"])
        self.assertEqual(names(static("Regular"), "10"), ["one", "zero"])

    def test_ambiguous_pairs_are_distinct_at_terminal_sizes(self):
        """∅ se distingue de Ø, ø y 0 más que en 0.009; el cero, de Ø y ø más que antes."""
        better = (("∅", "Ø"), ("∅", "ø"), ("0", "∅"), ("0", "Ø"), ("0", "ø"))
        for style, points in product(("Regular", "Bold"), POINTS):
            new, old = font_path(style), OFFICIAL_009 / f"Sumi-eMono-{style}.ttf"
            for a, b in better:
                d_new = difference(cell(new, a, points), cell(new, b, points))
                d_old = difference(cell(old, a, points), cell(old, b, points))
                self.assertGreaterEqual(d_new, d_old - 0.005, (style, points, a, b))
            self.assertGreater(difference(cell(new, "0", points), cell(new, "O", points)), .35, (style, points))


def split(coords, ends, flags):
    contours, start = [], 0
    for end in ends:
        contours.append([(x, y, "qcurve" if flags[i] & 1 else None)
                         for i, (x, y) in enumerate(coords[start:end + 1], start)])
        start = end + 1
    return contours


class Repertoire10G(unittest.TestCase):
    def test_new_characters_in_every_face(self):
        expected = {0x0218, 0x0219, 0x021A, 0x021B, 0x1E9E, 0x20B4, 0x20B1, 0x2015, 0x2423, 0x2303, 0x21E7,
                    0x232B, 0x2326, 0x23CE, 0x238B, 0x23FB, 0x2318, 0x2325}
        self.assertEqual(NEW_CODEPOINTS, expected)
        for font in (*Fonts.statics.values(), Fonts.variable_font):
            cmap = font.getBestCmap()
            self.assertTrue(expected <= set(cmap))
            self.assertFalse(any(0xE000 <= cp <= 0xF8FF for cp in cmap))

    def test_comma_below_matches_decomposed_sequence(self):
        """El compuesto dibuja la coma donde GPOS la ponía en 0.009 (base + U+0326).

        HarfBuzz recompone la secuencia descompuesta en el glifo precompuesto
        cuando la fuente lo tiene, así que la referencia es 0.009, que no lo tiene.
        """
        for char in "ȘșȚț":
            nfd = unicodedata.normalize("NFD", char)
            for style in ("Light", "Regular", "Bold"):
                self.assertEqual(len(names(static(style), nfd)), 1, (style, char))
                glyphs, positions = shape(official(style), nfd)
                self.assertEqual(glyphs[1], "uni0326")
                with TTFont(font_path(style)) as tt:
                    glyph = tt["glyf"][tt.getBestCmap()[ord(char)]]
                    self.assertTrue(glyph.isComposite())
                    comma = glyph.components[1]
                    self.assertEqual(comma.glyphName, "uni0326")
                    origin = positions[0].x_advance + positions[1].x_offset
                    self.assertEqual((comma.x, comma.y), (origin, positions[1].y_offset), (style, char))

    def test_case_sups_subs_frac(self):
        font = static("Regular")
        self.assertEqual(names(font, "¡¿", {"case": True}), ["exclamdown.case", "questiondown.case"])
        self.assertEqual(names(font, "x2+n", {"sups": True}), ["x", "twosuperior", "uni207A", "uni207F"])
        self.assertEqual(names(font, "H2O", {"subs": True}), ["H", "uni2082", "O"])
        self.assertEqual(names(font, "1/2 10/32", {"frac": True}),
                         ["onesuperior", "fraction", "uni2082", "space", "onesuperior", "uni2070", "fraction",
                          "uni2083", "uni2082"])
        self.assertEqual(names(font, "a/b 1/x", {"frac": True})[1], "slash")
        for feature in ("case", "sups", "subs", "frac"):
            _, positions = shape(font, "1/2 ¡x2!", {feature: True})
            self.assertTrue(all(p.x_advance == 600 for p in positions), feature)


class Interpolation(unittest.TestCase):
    def test_sweep_of_81_positions(self):
        regular = Fonts.statics[400]
        order, cmap = regular.getGlyphOrder(), regular.getBestCmap()
        signatures = {n: signature(regular["glyf"][n]) for n in order}
        invariant = {name for code, name in cmap.items() if 0x2500 <= code <= 0x259F or 0x2800 <= code <= 0x28FF}
        invariant_coords = {n: regular["glyf"][n].getCoordinates(regular["glyf"])[0] for n in invariant}
        approved_new = set(REPLACED) | set(ADDED)
        self.assertEqual(len(SWEEP), 81)
        for weight in SWEEP:
            with instance(weight) as t:
                self.assertEqual(t.getGlyphOrder(), order)
                self.assertEqual(t.getBestCmap(), cmap)
                self.assertEqual((t["hhea"].ascent, t["hhea"].descent, t["OS/2"].sxHeight,
                                  t["OS/2"].sCapHeight), (790, -240, 470, 630))
                glyf = t["glyf"]
                for name in order:
                    label = (weight, name)
                    glyph = glyf[name]
                    self.assertEqual(signature(glyph), signatures[name], label)
                    self.assertEqual(t["hmtx"][name][0], regular["hmtx"][name][0], label)
                    if name in invariant:
                        self.assertEqual(glyph.getCoordinates(glyf)[0], invariant_coords[name], label)
                    if name not in approved_new or not glyph.numberOfContours:
                        continue
                    glyph.recalcBounds(glyf)
                    cells = len(GLYPH_TO_SEQUENCE.get(name, "x"))
                    self.assertGreaterEqual(glyph.xMin, -600 * (cells - 1), label)
                    self.assertLessEqual(glyph.xMax, 600, label)
                    self.assertGreaterEqual(glyph.yMin, -240, label)
                    self.assertLessEqual(glyph.yMax, 790, label)

    def test_instances_match_statics(self):
        for weight, style in STYLES.items():
            with instance(weight) as t:
                static_font = Fonts.statics[weight]
                for name in {**REPLACED, **ADDED}:
                    coords = t["glyf"][name].getCoordinates(t["glyf"])[0].copy()
                    coords.toInt()
                    self.assertEqual(coords, static_font["glyf"][name].getCoordinates(static_font["glyf"])[0],
                                     (style, name))


class Editions(unittest.TestCase):
    """Edición NL (10C), WOFF2 (10F) y variante Nerd experimental."""

    def test_nl_has_no_programming_ligatures(self):
        from phase10.nl import nl_path
        for style in (*STYLES.values(), "Variable"):
            with TTFont(nl_path(style)) as nl, TTFont(font_path(style)) as main:
                self.assertEqual(nl.getBestCmap(), main.getBestCmap(), style)
                tags = {r.FeatureTag for r in nl["GSUB"].table.FeatureList.FeatureRecord}
                self.assertEqual(tags, {"ccmp", "zero", "cv01", "case", "sups", "subs", "sinf", "frac"}, style)
                order = set(nl.getGlyphOrder())
                self.assertFalse({n for n in order if n.endswith(".liga") or n == "operator.spacer"}, style)
                for name in nl.getGlyphOrder():
                    self.assertEqual(nl["glyf"][name].getCoordinates(nl["glyf"])[0],
                                     main["glyf"][name].getCoordinates(main["glyf"])[0], (style, name))
                    self.assertEqual(nl["hmtx"][name][0], main["hmtx"][name][0], (style, name))
                self.assertTrue(nl["name"].getDebugName(16).startswith("Sumi-eMono NL"), style)

    def test_nl_shapes_like_the_main_family_without_calt(self):
        from phase10.nl import nl_path
        nl, main = hb_font(nl_path("Regular")), static("Regular")
        texts = [*LIGATURES, *CATALOGUE, "Ș ș Ț ț ẞ", unicodedata.normalize("NFD", "ÁÉÍÓÚ ñ ǅ ő ű ď ľ ť ά ΐ"),
                 "1/2", "x2", "¡HOLA!"]
        for text in texts:
            for features in ({}, {"frac": True}, {"sups": True}, {"case": True}, {"zero": True}):
                a, pa = shape(nl, text, features)
                b, pb = shape(main, text, {"calt": False, **features})
                self.assertEqual(a, b, (text, features))
                self.assertEqual([(p.x_advance, p.x_offset, p.y_offset) for p in pa],
                                 [(p.x_advance, p.x_offset, p.y_offset) for p in pb], (text, features))

    def test_woff2_round_trip(self):
        import json
        report = json.loads((OUTPUT / "web/compatibilidad.json").read_text())
        self.assertEqual(len(report["roundtrip"]), 12)
        self.assertEqual(report["fallos"], [])
        from phase10.web import roundtrip
        for name in ("Sumi-eMono-Regular", "Sumi-eMono-Variable", "Sumi-eMono-NL-Variable"):
            source = font_path(name.split("-")[-1]) if "-NL-" not in name else None
            if source is None:
                from phase10.nl import nl_path
                source = nl_path("Variable")
            self.assertEqual(roundtrip(OUTPUT / "web" / f"{name}.woff2", source)["problemas"], [], name)

    def test_nerd_variant_keeps_the_original_and_the_icons(self):
        from phase10.nerd import nerd_path
        official_nerd = OFFICIAL_009.parents[1] / "0.008/static/Sumi-eMonoNerdFontMono-Regular.ttf"
        with TTFont(nerd_path("Regular")) as nerd, TTFont(font_path("Regular")) as main, \
                TTFont(official_nerd) as old:
            order = main.getGlyphOrder()
            self.assertEqual(nerd.getGlyphOrder()[:len(order)], order)
            for name in order:
                self.assertEqual(nerd["glyf"][name].getCoordinates(nerd["glyf"])[0],
                                 main["glyf"][name].getCoordinates(main["glyf"])[0], name)
            icons = [n for n in nerd.getGlyphOrder() if n.startswith("nf.")]
            self.assertEqual(len(icons), 10487)
            for name in icons:
                self.assertEqual(nerd["hmtx"][name][0], 600)
                self.assertEqual(nerd["glyf"][name].getCoordinates(nerd["glyf"])[0],
                                 old["glyf"][name].getCoordinates(old["glyf"])[0], name)
            cmap = nerd.getBestCmap()
            self.assertEqual(cmap[0x23FB], "uni23FB")
            self.assertEqual({cp: n for cp, n in cmap.items() if cp in main.getBestCmap()}, main.getBestCmap())


if __name__ == "__main__":
    unittest.main()
