# Copyright (c) 2026 kitasa-elburakku
# SPDX-License-Identifier: MIT
"""Checks of the official Sumi-eMono 0.009 that run from this repository alone.

Run by `make test`, after `make fonts reference`:

1. Consolidation: build/0.009 holds the approved bytes (manifest digest pinned
   in phase9k.consolidate) and phase9k.release rebuilds the six faces byte for
   byte from 0.007 in a temporary directory.
2. Tables and names: only name and head.fontRevision/checkSumAdjustment differ
   from 0.007; the approved name records; 1009 characters, 1056 glyphs;
   fsType 0; OS/2 identical to 0.007.
3. References: the rebuilt 0.006 and 0.007 match their pinned manifests.
4. The phase 7 suite on build/0.009 (10 609 pairs, 81 axis positions, NFC/NFD,
   marks, geometry, overlays...).

Left out, and reported as skipped: the phase 7 tests about the experimental
paths, names and sources (1 and 2 replace them) and the four 7K.1 correction
tests, which compare against a frozen 7K snapshot that is not distributed.
The checks of the historical archives and of the 0.008 variant are not part
of this repository.

    PYTHONPATH=scripts:tests/phase7 python tests/public/check_release_009.py
"""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from fontTools.ttLib import TTFont

from build_font import ROOT
from phase9k.common import COPYRIGHT, DESIGNER, FAMILY, LICENSE_URL, SOURCE
from phase9k.consolidate import OFFICIAL, check
from phase9k.release import STYLES_AND_VARIABLE, build, candidate_names, compare, face_path
import test_phase7

REPLACED = {"test_experimental_paths_only", "test_protected_metrics_and_metadata",
            "test_reproducible_sources_and_binaries"}
NOT_DISTRIBUTED = {"CorrectionTests"}


def official(style):
    return face_path(style, OFFICIAL)


def sha256sum(manifest):
    return subprocess.run(["sha256sum", "-c", manifest], cwd=ROOT, capture_output=True, text=True)


class ReleaseTests(unittest.TestCase):
    def test_consolidated_bytes(self):
        self.assertEqual(check(), 6)
        result = sha256sum("build/0.009/SHA256SUMS")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_reproducible_from_007(self):
        with TemporaryDirectory(prefix="sumi009-") as temporary:
            build(Path(temporary))
            for style in STYLES_AND_VARIABLE:
                self.assertEqual(face_path(style, Path(temporary)).read_bytes(), official(style).read_bytes(), style)

    def test_tables_and_names(self):
        for style in STYLES_AND_VARIABLE:
            with self.subTest(style=style), TTFont(face_path(style, SOURCE), checkChecksums=2) as before, \
                    TTFont(official(style), checkChecksums=2) as font:
                compare(before, font, style)
                self.assertEqual(font["OS/2"].compile(font), before["OS/2"].compile(before))
                self.assertEqual(font["OS/2"].fsType, 0)
                self.assertEqual(len(font.getBestCmap()), 1009)
                self.assertEqual(len(font.getGlyphOrder()), 1056)
                names = {r.nameID: r.toUnicode() for r in font["name"].names if r.platformID == 3}
                for name_id, value in candidate_names(style).items():
                    self.assertEqual(names[name_id], value, name_id)
                self.assertEqual(names[0], COPYRIGHT)
                self.assertEqual(names[9], DESIGNER)
                self.assertEqual(names[14], LICENSE_URL)
                self.assertEqual(names[16], FAMILY)
                self.assertEqual(round(font["head"].fontRevision, 3), 0.009)

    def test_rebuilt_references(self):
        for manifest in ("build/0.006/SHA256SUMS", "build/0.007/SHA256SUMS"):
            result = sha256sum(manifest)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


def release_suite():
    test_phase7.font_path = lambda style, output=None: official(style)
    test_phase7.FAMILY = FAMILY
    suite = unittest.TestSuite()
    for test in unittest.defaultTestLoader.loadTestsFromModule(test_phase7):
        for case in test:
            cls, name = type(case), case._testMethodName
            if cls.__name__ in NOT_DISTRIBUTED:
                cls.__unittest_skip__ = True
                cls.__unittest_skip_why__ = "needs the frozen 7K snapshot, not distributed"
            elif name in REPLACED:
                setattr(cls, name, unittest.skip("replaced by ReleaseTests")(getattr(cls, name)))
            suite.addTest(case)
    return suite


if __name__ == "__main__":
    runner = unittest.TextTestRunner(verbosity=2)
    first = runner.run(unittest.defaultTestLoader.loadTestsFromTestCase(ReleaseTests))
    second = runner.run(release_suite())
    raise SystemExit(not (first.wasSuccessful() and second.wasSuccessful()))
