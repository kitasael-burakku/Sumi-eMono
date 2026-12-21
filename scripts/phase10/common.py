"""Rutas y nombres comunes de la fase 10 (experimental, nunca oficial)."""
from build_font import ROOT

SOURCE = ROOT / "sources/phase10"
PHASE7_SOURCE = ROOT / "sources/phase7"
OUTPUT = ROOT / "build/phase10"
DESIGNSPACE = SOURCE / "Sumi-eMono.designspace"
RECORD = SOURCE / "generated.json"
# Maestros compilados de 0.007: los glifos aprobados deben seguir idénticos.
PHASE7_DIRECT = ROOT / "build/phase7/direct"
OFFICIAL_009 = ROOT / "build/0.009/static"

FAMILY = "Sumi-eMono 010 Experimental"
PS = "Sumi-eMono-010Experimental"
VERSION = "0.010"
STYLES = {300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}
MASTERS = {300: "Light", 400: "Regular", 700: "Bold"}
CELL = 600


def ufo(weight, root=SOURCE):
    return root / f"Sumi-eMono-{MASTERS[weight]}.ufo"


def font_path(style, output=OUTPUT):
    return output / f"Sumi-eMono-{style}.ttf"
