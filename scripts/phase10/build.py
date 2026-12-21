"""Compila los maestros de la fase 10, la variable y las cinco estáticas.

Mismo montaje que las fases 6 y 7 (compilador histórico por maestro,
``varLib`` e instanciador) con dos diferencias:

* ``calt`` se genera con :func:`phase10.features.operator_features` (vecinos
  selectivos). ``build_font.py`` no se modifica: el sustituto se inyecta solo
  durante la compilación de estos maestros y se restaura después.
* Puerta: en cada maestro, los glifos de 0.007 (``build/phase7/direct``)
  conservan orden, contornos, avances y puntos de código, salvo las variantes
  eliminadas y los glifos redibujados con aprobación (cero, ``∅``, ``<=>`` y
  tuberías). Los glifos nuevos van al final.

La salida va siempre a ``build/phase10`` (o a otro directorio experimental).
"""
import argparse
from contextlib import contextmanager
from pathlib import Path

from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.ttLib import TTFont
from fontTools.varLib import build as build_variable
from fontTools.varLib.instancer import OverlapMode, instantiateVariableFont

import build_font
from build_font import ROOT, compile_master, save_font
from phase6.build import signature
from phase7.build import set_stat
from phase10 import features
from phase10.common import (DESIGNSPACE, FAMILY, MASTERS, OFFICIAL_009, OUTPUT, PHASE7_DIRECT, PS, STYLES, VERSION,
                            font_path)


@contextmanager
def phase10_calt():
    original = build_font.operator_features
    build_font.operator_features = features.operator_features
    try:
        yield
    finally:
        build_font.operator_features = original


def licence_names():
    """Registros de licencia y autoría aprobados en 9K, tomados de 0.009.

    ID 0 (copyright y RFN), 9 (diseñadora), 13 (texto OFL 1.1) y 14 (URL).
    La candidata experimental es un derivado de 0.009 con los mismos titulares.
    """
    with TTFont(OFFICIAL_009 / "Sumi-eMono-Regular.ttf") as official:
        return {record.nameID: record.toUnicode() for record in official["name"].names
                if record.nameID in (0, 9, 13, 14) and record.platformID == 3}


def set_names(font, style, weight, *, variable=False, family=FAMILY, ps=PS):
    legacy_family = family if style in {"Regular", "Bold"} else f"{family} {style}"
    ps_name = f"{ps}-{'Variable' if variable else style}"
    names = {
        1: legacy_family, 2: style if style == "Bold" else "Regular",
        3: f"{ps_name};{VERSION}", 4: f"{family} Variable" if variable else f"{family} {style}",
        5: f"Version {VERSION} Experimental", 6: ps_name, 16: family, 17: style,
        10: "Sumi-eMono 0.010 experimental: candidata para revisión, no es una versión oficial.",
        **licence_names(),
    }
    if variable:
        names[25] = ps
    table = font["name"]
    for record in list(table.names):
        # Las estáticas no llevan el prefijo PostScript de la variable (ID 25),
        # igual que las oficiales.
        if record.nameID in names or (record.nameID == 25 and not variable):
            table.removeNames(record.nameID, record.platformID, record.platEncID, record.langID)
    for identifier, value in names.items():
        table.setName(value, identifier, 3, 1, 0x409)
        table.setName(value, identifier, 1, 0, 0)
    os2 = font["OS/2"]
    os2.usWeightClass = int(weight)
    os2.fsSelection &= ~((1 << 5) | (1 << 6))
    if style == "Bold":
        os2.fsSelection |= 1 << 5
    elif style == "Regular":
        os2.fsSelection |= 1 << 6
    font["head"].macStyle = 1 if style == "Bold" else 0
    panose_weight = {300: 3, 400: 5, 500: 6, 600: 7, 700: 8}[weight]
    if isinstance(os2.panose, dict):
        os2.panose["bWeight"] = panose_weight
    else:
        os2.panose.bWeight = panose_weight


def validate_masters(fonts, replaced=None):
    """Los glifos de 0.007 siguen intactos en cada maestro salvo los aprobados.

    Puerta de la fase 10: el orden de 0.007 (sin las variantes eliminadas) es
    el comienzo del orden nuevo, ningún punto de código de 0.007 cambia de
    glifo, y cada glifo de 0.007 conserva estructura, avance y contorno salvo
    los redibujados con aprobación (:data:`phase10.extend` ``REPLACED``).
    """
    from phase10.extend import REMOVED
    if replaced is None:
        from phase10.extend import phase10_glyphs
        replaced = set(phase10_glyphs()[0])
    for weight, font in fonts.items():
        with TTFont(font_path(MASTERS[weight], PHASE7_DIRECT)) as approved:
            order = [name for name in approved.getGlyphOrder() if name not in REMOVED]
            if font.getGlyphOrder()[:len(order)] != order:
                raise ValueError(f"{weight}: cambió el orden de glifos de 0.007")
            new_cmap, old_cmap = font.getBestCmap(), approved.getBestCmap()
            changed = {cp for cp, name in old_cmap.items() if new_cmap.get(cp) != name}
            if changed:
                raise ValueError(f"{weight}: cambió el cmap de 0.007 en {sorted(changed)[:5]}")
            for name in order:
                if name in replaced:
                    continue
                glyph, old = font["glyf"][name], approved["glyf"][name]
                if signature(glyph) != signature(old) or font["hmtx"][name] != approved["hmtx"][name]:
                    raise ValueError(f"{weight}: {name} cambió de estructura o métricas")
                if glyph.getCoordinates(font["glyf"])[0] != old.getCoordinates(approved["glyf"])[0]:
                    raise ValueError(f"{weight}: {name} cambió de contorno")


def build(output=OUTPUT, designspace=DESIGNSPACE):
    output = Path(output).resolve()
    protected = [ROOT / "build" / name for name in ("0.005", "0.006", "0.007", "0.008", "0.009", "phase6", "phase7")]
    if output == ROOT / "build" or output.is_relative_to(ROOT / "baselines") or \
            any(output.is_relative_to(path) for path in protected):
        raise ValueError("Elegir un directorio experimental de salida")
    doc = DesignSpaceDocument.fromfile(designspace)
    masters = {}
    with phase10_calt():
        for source in doc.sources:
            weight = source.location["Weight"]
            if weight not in MASTERS or weight in masters:
                raise ValueError(f"Ubicación inesperada {source.location}")
            font = compile_master(Path(source.path)).font
            set_names(font, source.styleName, weight)
            masters[weight] = source.font = font
    if set(masters) != set(MASTERS):
        raise ValueError("El designspace debe dar los tres maestros")
    validate_masters(masters)

    vf, _, _ = build_variable(doc, exclude=["STAT"], optimize=False)
    set_names(vf, "Regular", 400, variable=True)
    set_stat(vf, list(STYLES))
    save_font(vf, font_path("Variable", output))
    direct = output / "direct"
    for weight, font in masters.items():
        set_stat(font, [weight])
        save_font(font, font_path(STYLES[weight], direct))
    for weight, style in STYLES.items():
        font = instantiateVariableFont(vf, {"wght": weight}, overlap=OverlapMode.KEEP_AND_DONT_SET_FLAGS)
        set_names(font, style, weight)
        set_stat(font, [weight])
        save_font(font, font_path(style, output))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--designspace", type=Path, default=DESIGNSPACE)
    args = parser.parse_args()
    build(args.output, args.designspace)
