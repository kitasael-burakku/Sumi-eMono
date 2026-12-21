"""Rasterizado con FreeType para las pruebas y evaluaciones de la fase 10.

Usa ``freetype-py`` (FreeType 2.13, instalado solo en el venv local). Cada
glifo se dibuja en escala de grises en una celda fija (avance × altura de
línea) con su posición real en la celda, para comparar formas igual que las
ve un terminal: tamaños en puntos a 96 ppp (9 pt = 12 px).
"""
from functools import lru_cache

import freetype
import numpy as np

DPI = 96
POINTS = (9, 9.25, 11, 14)
MODES = {
    # nombre: (flags de carga, modo de render)
    "sin-hinting": (freetype.FT_LOAD_NO_HINTING, freetype.FT_RENDER_MODE_NORMAL),
    "light": (freetype.FT_LOAD_TARGET_LIGHT, freetype.FT_RENDER_MODE_LIGHT),
    "nativo": (freetype.FT_LOAD_NO_AUTOHINT | freetype.FT_LOAD_TARGET_NORMAL, freetype.FT_RENDER_MODE_NORMAL),
    "autohinter": (freetype.FT_LOAD_FORCE_AUTOHINT | freetype.FT_LOAD_TARGET_NORMAL, freetype.FT_RENDER_MODE_NORMAL),
}


def pixels(points):
    return points * DPI / 72


@lru_cache(maxsize=64)
def _face(path):
    return freetype.Face(str(path))


def cell(path, glyph, points, mode="sin-hinting", variation=None):
    """Máscara (alto × ancho, 0–255) de un glifo en su celda.

    ``glyph`` es un carácter o un nombre de glifo. La celda va de la línea
    ascendente (hhea 790) a la descendente (−240) y del origen al avance.
    """
    face = _face(str(path))
    if variation is not None:
        face.set_var_design_coords((variation,))
    size = pixels(points)
    face.set_char_size(int(round(size * 64)), 0, 72, 72)
    flags, render = MODES[mode]
    if len(glyph) == 1:
        index = face.get_char_index(ord(glyph))
    else:
        index = face.get_name_index(glyph.encode("ascii"))
    face.load_glyph(index, flags)
    face.glyph.render(render)
    bitmap = face.glyph.bitmap
    scale = size / face.units_per_EM
    ascent = int(np.ceil(790 * scale))
    height = ascent + int(np.ceil(240 * scale))
    width = max(1, int(round(face.glyph.advance.x / 64)))
    out = np.zeros((height + 4, width + 4), dtype=np.uint8)
    if bitmap.width and bitmap.rows:
        data = np.array(bitmap.buffer, dtype=np.uint8).reshape(bitmap.rows, bitmap.pitch)[:, :bitmap.width]
        top = ascent - face.glyph.bitmap_top + 2
        left = face.glyph.bitmap_left + 2
        y0, x0 = max(top, 0), max(left, 0)
        y1, x1 = min(top + bitmap.rows, out.shape[0]), min(left + bitmap.width, out.shape[1])
        out[y0:y1, x0:x1] = np.maximum(out[y0:y1, x0:x1], data[y0 - top:y1 - top, x0 - left:x1 - left])
    if variation is not None:
        face.set_var_design_coords((400,))
    return out


def difference(a, b):
    """Diferencia entre dos máscaras en [0, 1]: tinta distinta / tinta total."""
    h, w = max(a.shape[0], b.shape[0]), max(a.shape[1], b.shape[1])
    pa = np.zeros((h, w)), np.zeros((h, w))
    pa[0][:a.shape[0], :a.shape[1]] = a
    pa[1][:b.shape[0], :b.shape[1]] = b
    total = np.maximum(pa[0], pa[1]).sum()
    return float(np.abs(pa[0] - pa[1]).sum() / total) if total else 0.0


def sharpness(mask):
    """Fracción de la tinta en píxeles casi llenos (≥ 75 %): mide la nitidez."""
    ink = mask.astype(float).sum()
    return float(mask[mask >= 192].astype(float).sum() / ink) if ink else 0.0
