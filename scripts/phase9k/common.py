"""Shared constants of 9K: authorship, licences and the 0.009 local candidate.

Decisions of the author (9K brief): project and family name Sumi-eMono (ASCII
hyphen U+002D), copyright holder kitasa-elburakku, designer Keiko, year 2026,
SIL Open Font License 1.1 with Reserved Font Name "Sumi-eMono" for the font
software, MIT for the project's own code, candidate version 0.009, local only.
The historical releases keep their names ("Sumi eMono") and are never touched.
"""
from build_font import ROOT

FAMILY = "Sumi-eMono"
PS = "Sumi-eMono"
VARIABLE_PS = f"{PS}-Variable"
VERSION = "0.009"
HOLDER = "kitasa-elburakku"
DESIGNER = "Keiko"
YEAR = "2026"
RFN = "Sumi-eMono"
COPYRIGHT = f'Copyright (c) {YEAR}, {HOLDER}, with Reserved Font Name "{RFN}".'
MIT_COPYRIGHT = f"Copyright (c) {YEAR} {HOLDER}"
LICENSE_URL = "https://openfontlicense.org"

OUT = ROOT / "build/phase9k"
RELEASE = OUT / VERSION          # the candidate faces: static/ and variable/
SOURCE = ROOT / "build/0.007"    # official 0.007, read only
SOURCE_MANIFEST_SHA256 = "8e54c94c1b2705d9279a75324aa7877b4dbe24b155a9363aa46293112c814585"
UPSTREAM = ROOT / "packaging/licenses/upstream"
LICENCE_FILES = ("OFL.txt", "OFL-FAQ.txt", "LICENSE-MIT.txt", "FONTLOG.txt")
