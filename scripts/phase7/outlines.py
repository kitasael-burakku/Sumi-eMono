"""Outline hygiene of compiled fonts: overlaps, self-intersections, bounds.

The approved 0.006 family has no overlapping contours and no
self-intersections in any glyph (checked with skia-pathops: the signed area
of the outline equals the area after ``simplify``). Phase 7 keeps that
invariant in every static face and in intermediate instances of the variable
font, where interpolation could create overlaps that no master has.
"""
import io

import pathops
from fontTools.pens.areaPen import AreaPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import OverlapMode, instantiateVariableFont

# Rounding coordinates to integers can leave crossings of a fraction of a unit;
# anything below this many square units is reported apart as rounding noise.
NOISE = 4.0


def _area(path):
    pen = AreaPen()
    path.draw(pen)
    return pen.value


def overlap_area(glyph_set, name):
    """Doubly covered or reversed area of a glyph, in square units."""
    path = pathops.Path()
    glyph_set[name].draw(path.getPen(glyphSet=glyph_set))
    signed = abs(_area(path))
    path.simplify(fix_winding=True)
    return abs(signed - abs(_area(path)))


def audit(font):
    """Return {glyph: area} for every glyph with overlap above zero."""
    glyph_set = font.getGlyphSet()
    found = {}
    for name in font.getGlyphOrder():
        area = overlap_area(glyph_set, name)
        if area > 1e-6:
            found[name] = round(area, 2)
    return found


def instance(variable_path, weight):
    font = TTFont(variable_path)
    result = instantiateVariableFont(font, {"wght": weight}, overlap=OverlapMode.KEEP_AND_DONT_SET_FLAGS)
    buffer = io.BytesIO()
    result.save(buffer)
    buffer.seek(0)
    return TTFont(buffer)


def split(found):
    """(real problems, rounding noise)."""
    real = {k: v for k, v in found.items() if v > NOISE}
    noise = {k: v for k, v in found.items() if v <= NOISE}
    return real, noise
