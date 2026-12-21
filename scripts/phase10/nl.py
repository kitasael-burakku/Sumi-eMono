"""Edición NL (sin ligaduras de programación) de la experimental 0.010.

Se obtiene de los binarios de ``build/phase10`` con el subconjuntador de
fontTools: se conservan todos los puntos de código, todas las tablas y todas
las funciones OpenType salvo ``calt``. Los glifos que solo alcanzaba ``calt``
(``operator.spacer`` y las ligaduras ``*.liga``) desaparecen; la composición
Unicode (``ccmp``, ``mark``, ``mkmk``) y las funciones opcionales (``zero``,
``cv01``, ``case``, ``sups``, ``subs``, ``sinf``, ``frac``) quedan intactas.
La variable conserva ``fvar``, ``gvar``, ``HVAR`` y ``STAT``.

Familia «Sumi-eMono NL 010 Experimental», archivos en ``build/phase10/nl``.
"""
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

from build_font import save_font
from phase10.build import set_names
from phase10.common import OUTPUT, STYLES, font_path

NL_FAMILY = "Sumi-eMono NL 010 Experimental"
NL_PS = "Sumi-eMono-NL010Experimental"
NL_OUTPUT = OUTPUT / "nl"


def nl_path(style, output=NL_OUTPUT):
    return Path(output) / f"Sumi-eMono-NL-{style}.ttf"


def options():
    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    opts.name_languages = ["*"]
    opts.name_legacy = True
    opts.notdef_glyph = True
    opts.notdef_outline = True
    opts.recommended_glyphs = True
    opts.glyph_names = True
    opts.legacy_kern = True
    opts.hinting = True
    opts.drop_tables = []
    opts.passthrough_tables = True
    opts.prune_unicode_ranges = False
    opts.prune_codepage_ranges = False
    opts.recalc_bounds = False
    opts.recalc_timestamp = False
    opts.canonical_order = False
    return opts


def make_nl(source, target, style, weight, variable=False):
    font = TTFont(source, recalcTimestamp=False)
    feature_tags = {record.FeatureTag for record in font["GSUB"].table.FeatureList.FeatureRecord}
    opts = options()
    opts.layout_features = sorted(feature_tags - {"calt"}) + ["ccmp", "mark", "mkmk"]
    subsetter = subset.Subsetter(opts)
    subsetter.populate(unicodes=font.getBestCmap().keys())
    subsetter.subset(font)
    set_names(font, style, weight, variable=variable, family=NL_FAMILY, ps=NL_PS)
    save_font(font, target)
    return target


def build(output=NL_OUTPUT):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    for weight, style in STYLES.items():
        make_nl(font_path(style), nl_path(style, output), style, weight)
    make_nl(font_path("Variable"), nl_path("Variable", output), "Regular", 400, variable=True)


if __name__ == "__main__":
    build()
