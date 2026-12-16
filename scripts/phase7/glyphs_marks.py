"""Combining marks, spacing accents and new anchors on 0.006 bases (7B, 7C).

New marks keep the gesture of the approved ones: the dot above is the left dot
of the approved diaeresis, the caron is the approved circumflex turned over, and
the comma below, the turned comma and the vertical caron come from the approved
comma and apostrophe. Strokes use the calibrated mark nib of each master.
"""
from phase7 import strokes
from phase7.context import Result, add_anchors, register
from phase7.geometric import circle_contour

MARK_HEIGHT_TOP = 135  # stacking distance of the approved acute


def bounds(contours):
    return strokes.bounds(contours)


def centred(contours, x=0, bottom=None, top=None):
    x0, y0, x1, y1 = bounds(contours)
    dy = 0 if bottom is None and top is None else (bottom - y0 if bottom is not None else top - y1)
    return strokes.transform(contours, (1, 0, 0, 1, x - (x0 + x1) / 2, dy))


def scaled(contours, factor, x=0, bottom=None, top=None, rotate=False):
    matrix = (-factor, 0, 0, -factor, 0, 0) if rotate else (factor, 0, 0, factor, 0, 0)
    return centred(strokes.transform(contours, matrix), x, bottom, top)


def mark(m, text, factor=1.0):
    return m.union(m.stroke(text, m.mark.scaled(factor)))


# --- combining marks ---------------------------------------------------------

@register("uni0304", (0x0304,), strategy="trazo", group="7C", note="macrón")
def _(m):
    return Result(mark(m, "M -78 30 L 78 34"), anchors={"_top": (0, 0), "top": (0, 108)}, width=0, keep_y=True,
                  derive=1, derive_kind="mark")


@register("uni0306", (0x0306,), strategy="trazo", group="7C", note="breve")
def _(m):
    return Result(mark(m, "M -84 80 C -72 14 72 14 84 80"), anchors={"_top": (0, 0), "top": (0, 148)},
                  width=0, keep_y=True, derive=1, derive_kind="mark")


@register("uni0307", (0x0307,), strategy="derivado de la diéresis", deps=("uni0308",), group="7C",
          note="punto superior: punto izquierdo de la diéresis aprobada")
def _(m):
    dot = centred([m.outline("uni0308")[0]], 0)
    _, _, _, top = bounds(dot)
    return Result(dot, anchors={"_top": (0, 0), "top": (0, round(top) + 45)}, width=0)


@register("uni030A", (0x030A,), strategy="trazo", group="7C", note="anillo superior")
def _(m):
    ring = m.union(m.stroke("M 0 18 C 22 18 37 33 37 55 C 37 77 22 92 0 92 C -22 92 -37 77 -37 55 "
                            "C -37 33 -22 18 0 18 Z", m.mark.scaled(.6)))
    return Result(ring, anchors={"_top": (0, 0), "top": (0, 150)}, width=0, keep_y=True, derive=.6,
                  derive_kind="mark")


@register("uni030B", (0x030B,), strategy="trazo", group="7C", note="doble agudo")
def _(m):
    return Result(mark(m, "M -84 22 L -30 86 M 26 22 L 80 86", .9), anchors={"_top": (0, 0), "top": (0, 150)},
                  width=0, keep_y=True, derive=.9, derive_kind="mark")


@register("uni030C", (0x030C,), strategy="derivado del circunflejo", deps=("uni0302",), group="7C",
          note="carón: circunflejo aprobado invertido")
def _(m):
    flipped = strokes.transform(m.outline("uni0302"), (1, 0, 0, -.9, 0, 0))
    return Result(centred(flipped, 0, bottom=1), anchors={"_top": (0, 0), "top": (0, 150)}, width=0)


@register("uni0312", (0x0312,), strategy="derivado de la coma", deps=("comma",), group="7C",
          note="coma girada superior (ģ)")
def _(m):
    comma = scaled(m.outline("comma"), .6, 0, bottom=4, rotate=True)
    return Result(comma, anchors={"_top": (0, 0), "top": (0, 170)}, width=0)


@register("uni0326", (0x0326,), strategy="derivado de la coma", deps=("comma",), group="7C",
          note="coma inferior")
def _(m):
    comma = scaled(m.outline("comma"), .6, 0, top=-34)
    return Result(comma, anchors={"_bottom": (0, 0)}, width=0)


@register("uni0327", (0x0327,), strategy="trazo", group="7C", note="cedilla")
def _(m):
    return Result(mark(m, "M 6 -48 L 6 -70 Q 74 -72 74 -118 Q 74 -166 -48 -162"),
                  anchors={"_bottom": (0, 0)}, width=0, keep_y=True, derive=1, derive_kind="mark")


@register("uni0328", (0x0328,), strategy="trazo", group="7C", note="ogonek")
def _(m):
    return Result(mark(m, "M 4 -52 Q -66 -84 -64 -130 Q -62 -176 34 -170"),
                  anchors={"_ogonek": (0, 0)}, width=0, keep_y=True, derive=1, derive_kind="mark")


@register("caroncomb.alt", strategy="derivado del apóstrofo", deps=("quoteright",), group="7C",
          note="carón vertical de ď ľ ť Ľ (sin código propio)")
def _(m):
    quote = scaled(m.outline("quoteright"), .62, 0)
    x0, y0, _, _ = bounds(quote)
    quote = strokes.transform(quote, (1, 0, 0, 1, -x0, -y0))
    return Result(quote, anchors={"_topright": (0, 0)}, width=0)


@register("tonoscomb", strategy="trazo", group="7G", note="tonos griego sobre minúscula (sin código propio)")
def _(m):
    return Result(mark(m, "M -22 14 L 30 98"), anchors={"_top": (0, 0), "top": (0, 150)}, width=0, keep_y=True,
                  derive=1, derive_kind="mark")


@register("tonos.case", strategy="trazo", group="7G", note="tonos a la izquierda de la mayúscula (sin código propio)")
def _(m):
    return Result(mark(m, "M 0 0 L 46 84"), anchors={"_tonos": (0, 0)}, width=0, keep_y=True,
                  derive=1, derive_kind="mark")


@register("uni0344", (0x0344,), strategy="diéresis aprobada y tonos", deps=("uni0308",), group="7G",
          note="diéresis con tonos")
def _(m):
    left, right = sorted(m.outline("uni0308"), key=lambda c: strokes.bounds([c])[0])
    dots = strokes.transform([left], (1, 0, 0, 1, -30, 0)) + strokes.transform([right], (1, 0, 0, 1, 30, 0))
    tonos = mark(m, "M -4 42 L 24 128")
    # The dots open up to leave room for the tonos; they stay separate contours.
    return Result(tonos, anchors={"_top": (0, 0), "top": (0, 170)}, width=0, derive=1, derive_kind="mark",
                  extra=dots)


# --- spacing accents --------------------------------------------------------

SPACING_Y = 540


def spacing(name, codepoint, mark_name, y=SPACING_Y, x=300, group="7C"):
    @register(name, (codepoint,), strategy="compuesto", deps=(mark_name,), group=group,
              note=f"forma espaciadora de {mark_name}")
    def _(m):
        return Result(components=[(mark_name, x, y)])


spacing("dieresis", 0x00A8, "uni0308", group="7B")
spacing("macron", 0x00AF, "uni0304", group="7B")
spacing("acute", 0x00B4, "acutecomb", group="7B")
spacing("cedilla", 0x00B8, "uni0327", y=0, group="7B")
spacing("circumflex", 0x02C6, "uni0302")
spacing("caron", 0x02C7, "uni030C")
spacing("breve", 0x02D8, "uni0306")
spacing("dotaccent", 0x02D9, "uni0307")
spacing("ring", 0x02DA, "uni030A")
spacing("ogonek", 0x02DB, "uni0328", y=0, x=330)
spacing("tilde", 0x02DC, "tildecomb")
spacing("hungarumlaut", 0x02DD, "uni030B")
spacing("tonos", 0x0384, "tonoscomb", group="7G")
spacing("dieresistonos", 0x0385, "uni0344", group="7G")


# --- anchors added to approved bases ------------------------------------------

def grow(m):
    """Horizontal growth of a stem edge from Regular to this master."""
    return m.pick(-11, 0, 23)


BOTTOM = {"C": 296, "c": 299, "S": 303, "s": 294, "T": 302, "t": 282, "G": 296, "K": 300, "k": 298,
          "L": 300, "l": 290, "N": 298, "n": 300, "R": 300, "r": 180}
OGONEK = {"A": 500, "a": 478, "E": 440, "e": 330, "I": 350, "i": 300, "U": 340, "u": 478}
TOPRIGHT = {"d": (516, 520), "l": (342, 525), "t": (352, 505), "L": (214, 500)}


def _bottom(name, x):
    @add_anchors(name)
    def _(m):
        anchors = {"bottom": (x, 0)}
        if name in OGONEK:
            anchors["ogonek"] = (OGONEK[name], 0)
        if name in TOPRIGHT:
            tx, ty = TOPRIGHT[name]
            anchors["topright"] = (tx + grow(m), ty)
        return anchors


for _name in sorted(set(BOTTOM) | set(OGONEK) | set(TOPRIGHT)):
    _bottom(_name, BOTTOM.get(_name, 300))
