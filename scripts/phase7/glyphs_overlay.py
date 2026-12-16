"""U+0338 COMBINING LONG SOLIDUS OVERLAY (7K.1, authorised by the author).

Registered last so that the glyph order of 7K stays unchanged and the new
glyph is appended at the end.

The stroke is the slash of ∉ (same skeleton, same calibrated nib in each
master, so its weight follows wght like the operators), moved one cell to the
left: the mark has no advance and, after a 600-unit base, its own drawing
already sits on the middle of the base cell, centred on the mathematical axis
(y = 313, the centre of − and of the arrows). The GPOS attachment
(``_overlay`` here, ``overlay`` at (300, 313) on every spacing base, see
phase7.features.overlay_features) places it in that same position, so the
overlay is identical with and without mark positioning.

The precomposed ≠ ∉ ∄ have their own slashes (≠ is approved in 0.006 with a
short one); a ccmp ligature turns base + U+0338 into the precomposed glyph,
so NFD draws exactly the NFC outline.
"""
from phase7.context import Result, register
from phase7.glyphs_latin import letter

AXIS = 313
SLASH = "M -422 0 L -170 626"   # the slash of ∉ ("M 178 0 L 430 626") one cell to the left


@register("uni0338", (0x0338,), strategy="trazo (la barra de ∉)", group="7K.1",
          note="barra larga superpuesta, centrada en el eje matemático de la celda anterior")
def _(m):
    result = letter(m, SLASH, keep_y=False)
    result.width = 0
    result.anchors = {"_overlay": (-300, AXIS)}
    return result
