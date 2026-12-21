# Copyright (c) 2026 kitasa-elburakku
# SPDX-License-Identifier: MIT
"""Checks of the official Sumi-eMono 0.010 that run from this repository alone.

Run by `make test`, after `make fonts reference`:

1. Consolidation: build/0.010 is rebuilt byte for byte, in a temporary
   directory, from the approved candidate (its manifest digest is pinned in
   phase10.release), and matches build/0.010/SHA256SUMS.
2. Tables and names: against the candidate, only name and
   head.checkSumAdjustment differ; the official name records, with no
   experimental name left; 1027 characters; 1110 glyphs (Sumi-eMono) and 1032
   (Sumi-eMono NL); fsType 0; vertical metrics, widths and weights equal to
   0.009.
3. Web: every WOFF2 decompresses to its official TTF without loss.
4. References: the rebuilt 0.006, 0.007 and 0.009 match their pinned manifests.
5. The phase 10 suite on the official files of both editions (approved glyphs,
   77 ligatures and the 19 881-pair conflict matrix, zero and empty set,
   repertoire, 81-position weight sweep, NL edition...).

Reported as skipped, not as passed: the phase 10 tests about the experimental
output paths and names and about the experimental WOFF2 browser report (1 to
3 replace them), and the test of the Nerd Font Mono variant, which is not part
of this repository.

    PYTHONPATH=scripts:tests/phase10 python tests/public/check_release_010.py
"""
import subprocess
import unittest

from fontTools.ttLib import TTFont

from build_font import ROOT
from phase9k.common import COPYRIGHT, DESIGNER, LICENSE_URL
from phase10 import nl
from phase10.release import EDITIONS, STYLES_AND_VARIABLE, check, compare, names
from phase10.web import roundtrip
import test_phase10

SKIPPED = {
    "test_experimental_output_only": "checks the experimental build; replaced by ReleaseTests",
    "test_woff2_round_trip": "reads the browser report of the experimental build; replaced by ReleaseTests.test_web",
    "test_nerd_variant_keeps_the_original_and_the_icons": "the Nerd Font Mono variant is not part of this repository",
}
OFFICIAL_009 = ROOT / "build/0.009"
GLYPHS = {"normal": 1110, "nl": 1032}
VERTICAL = ("usWeightClass", "fsType", "sTypoAscender", "sTypoDescender", "sTypoLineGap", "usWinAscent",
            "usWinDescent", "sxHeight", "sCapHeight", "xAvgCharWidth")


def run(*command):
    return subprocess.run(command, cwd=ROOT, capture_output=True, text=True)


class ReleaseTests(unittest.TestCase):
    def test_consolidated_and_reproducible(self):
        self.assertEqual(check(), 24)
        result = run("sha256sum", "-c", "build/0.010/SHA256SUMS")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_tables_and_names(self):
        for edition in EDITIONS:
            for style in STYLES_AND_VARIABLE:
                with self.subTest(edition=edition.key, style=style), \
                        TTFont(edition.candidate(style), checkChecksums=2) as before, \
                        TTFont(edition.official(style), checkChecksums=2) as font:
                    compare(before, font, style)
                    self.assertEqual(len(font.getBestCmap()), 1027)
                    self.assertEqual(len(font.getGlyphOrder()), GLYPHS[edition.key])
                    records = {r.nameID: r.toUnicode() for r in font["name"].names if r.platformID == 3}
                    for name_id, value in names(edition, style).items():
                        self.assertEqual(records[name_id], value, name_id)
                    self.assertEqual(records[0], COPYRIGHT)
                    self.assertEqual(records[9], DESIGNER)
                    self.assertEqual(records[14], LICENSE_URL)
                    self.assertFalse([r for r in font["name"].names if "Experimental" in r.toUnicode()])
                    self.assertEqual(round(font["head"].fontRevision, 3), 0.010)
                    reference = OFFICIAL_009 / ("variable" if style == "Variable" else "static") / \
                        f"Sumi-eMono-{style}.ttf"
                    with TTFont(reference) as old:
                        for field in VERTICAL:
                            self.assertEqual(getattr(font["OS/2"], field), getattr(old["OS/2"], field), field)
                        for field in ("ascent", "descent", "lineGap", "advanceWidthMax"):
                            self.assertEqual(getattr(font["hhea"], field), getattr(old["hhea"], field), field)
                        self.assertEqual(font["post"].isFixedPitch, old["post"].isFixedPitch)

    def test_web(self):
        for edition in EDITIONS:
            for style in STYLES_AND_VARIABLE:
                with self.subTest(edition=edition.key, style=style):
                    self.assertEqual(roundtrip(edition.woff2(style), edition.official(style))["problemas"], [])

    def test_rebuilt_references(self):
        for manifest in ("build/0.006/SHA256SUMS", "build/0.007/SHA256SUMS", "build/0.009/SHA256SUMS"):
            result = run("sha256sum", "-c", manifest)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


def release_suite():
    normal, nl_edition = EDITIONS
    test_phase10.font_path = lambda style, output=None: normal.official(style)
    nl.nl_path = lambda style, output=None: nl_edition.official(style)
    for cached in (test_phase10.static, test_phase10.variable):
        cached.cache_clear()
    suite = unittest.TestSuite()
    for test in unittest.defaultTestLoader.loadTestsFromModule(test_phase10):
        for case in test:
            cls, name = type(case), case._testMethodName
            if name in SKIPPED:
                setattr(cls, name, unittest.skip(SKIPPED[name])(getattr(cls, name)))
            suite.addTest(case)
    return suite


if __name__ == "__main__":
    runner = unittest.TextTestRunner(verbosity=2)
    first = runner.run(unittest.defaultTestLoader.loadTestsFromTestCase(ReleaseTests))
    second = runner.run(release_suite())
    raise SystemExit(not (first.wasSuccessful() and second.wasSuccessful()))
