"""Mathematics, engineering, currency, superscripts, arrows and interface
symbols (7H, 7I), plus the Latin-1 superscripts and ordinals.

Arrows derive from the approved → and ←: rotations, reflections and unions of
their halves keep the approved head. Superscripts and subscripts are the
approved digits and letters reduced to 60 % and emboldened so their stroke
stays close to 72 % of the full-size stem. Filled geometric shapes keep the
same outline in the three masters; outlined shapes follow the weight.
"""
from phase7 import strokes
from phase7.context import Result, register
from phase7.geometric import circle_contour
from phase7.glyphs_latin import letter
from phase7.strokes import Nib

AXIS = 313  # centre of − and the approved arrows
SUPER_SCALE = .6
SUPER_BOTTOM = 260
SUB_BOTTOM = -110
INFERIOR_SHIFT = -SUB_BOTTOM  # moves a subscript digit onto the baseline (fractions)


def rect(x0, y0, x1, y1):
    return [[(x0, y0, "line"), (x0, y1, "line"), (x1, y1, "line"), (x1, y0, "line")]]


def polygon(*points):
    return [[(x, y, "line") for x, y in reversed(points)]] if _ccw(points) else [[(x, y, "line") for x, y in points]]


def _ccw(points):
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]))
    return area > 0


def bar_nib(m):
    """Nib whose horizontal stroke matches the approved hyphen (54/74/114)."""
    return Nib(m.nib.hx, m.pick(27, 37, 57))


ARROW_DERIVE = .6  # Light/Bold growth that keeps the approved arrow shaft (61/73/97)


def arrow_nib(m):
    """Round nib whose stroke matches the shaft of the approved arrows."""
    r = m.pick(30.5, 36.5, 48.5)
    return Nib(r, r)


def arrow_result(contours):
    return Result(contours, derive=ARROW_DERIVE)


def boost(m):
    """Emboldening that keeps a 60 % reduction near 72 % of the stem."""
    return m.pick(3.5, 5, 7.5)


# Reduced glyphs whose Bold boost must stay lower: with 7.5 the opening
# between the diagonal and the stem of the 4 closes into a pinch, which breaks
# the interpolation structure (measured: it stays open up to 5.5).
BOLD_BOOST_LIMIT = {"four": 5.5}


def reduced(m, name, bottom, x=300, scale=SUPER_SCALE, baseline=0):
    """Approved glyph scaled and emboldened; ``baseline`` of the original lands at ``bottom``."""
    contours = strokes.transform(m.outline(name), (scale, 0, 0, scale, 0, 0))
    # The compensation is calibrated for 60 %; smaller reductions get less.
    amount = boost(m)
    if name in BOLD_BOOST_LIMIT and m.weight == 700:
        amount = min(amount, BOLD_BOOST_LIMIT[name])
    contours = strokes.clean(strokes.embolden(contours, amount * min(1.0, scale / SUPER_SCALE)))
    x0, _, x1, _ = strokes.bounds(contours)
    return strokes.transform(contours, (1, 0, 0, 1, x - (x0 + x1) / 2, bottom - baseline * scale))


# --- superscripts, subscripts and ordinals ------------------------------------

DIGITS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
SUPERIOR = {"zero": 0x2070, "one": 0x00B9, "two": 0x00B2, "three": 0x00B3, "four": 0x2074, "five": 0x2075,
            "six": 0x2076, "seven": 0x2077, "eight": 0x2078, "nine": 0x2079}
SUPER_NAMES = {"one": "onesuperior", "two": "twosuperior", "three": "threesuperior"}
SUPER_OPS = {"plus": 0x207A, "minus": 0x207B, "equal": 0x207C, "parenleft": 0x207D, "parenright": 0x207E}
SUB_OPS = {"plus": 0x208A, "minus": 0x208B, "equal": 0x208C, "parenleft": 0x208D, "parenright": 0x208E}
SUPER_LETTERS = {"i": 0x2071, "n": 0x207F}
SUB_LETTERS = {"a": 0x2090, "e": 0x2091, "o": 0x2092, "x": 0x2093, "h": 0x2095, "k": 0x2096, "l": 0x2097,
               "m": 0x2098, "n": 0x2099, "p": 0x209A, "s": 0x209B, "t": 0x209C,
               "i": 0x1D62, "r": 0x1D63, "u": 0x1D64, "v": 0x1D65}


def _reduced(name, code, base, bottom, group="7H", ops=False):
    @register(name, (code,), strategy=f"derivado de {base} (60 % y compensación de trazo)", deps=(base,),
              group=group)
    def _(m):
        if ops:  # operators keep their vertical centre on the reduced digits
            contours = reduced(m, base, 0)
            _, y0, _, y1 = strokes.bounds(contours)
            centre = bottom + 189
            contours = strokes.transform(contours, (1, 0, 0, 1, 0, centre - (y0 + y1) / 2))
        else:
            contours = reduced(m, base, bottom)
        return Result(contours)


for _digit, _code in SUPERIOR.items():
    _reduced(SUPER_NAMES.get(_digit, f"uni{_code:04X}"), _code, _digit, SUPER_BOTTOM,
             group="7B" if _code < 0x100 else "7H")
for _index, _digit in enumerate(DIGITS):
    _reduced(f"uni{0x2080 + _index:04X}", 0x2080 + _index, _digit, SUB_BOTTOM)
for _op, _code in SUPER_OPS.items():
    _reduced(f"uni{_code:04X}", _code, _op, SUPER_BOTTOM, ops=True)
for _op, _code in SUB_OPS.items():
    _reduced(f"uni{_code:04X}", _code, _op, SUB_BOTTOM, ops=True)
for _letter, _code in SUPER_LETTERS.items():
    _reduced(f"uni{_code:04X}", _code, _letter, SUPER_BOTTOM)
for _letter, _code in SUB_LETTERS.items():
    _reduced(f"uni{_code:04X}", _code, _letter, SUB_BOTTOM)


def ordinal(m, base):
    body = reduced(m, base, 376, scale=.56)
    return letter(m, body, "M 196 276 L 404 276", keep_y=False, nib=bar_nib(m).scaled(.8))


@register("ordfeminine", (0x00AA,), strategy="derivado de a y trazo", deps=("a",), group="7B")
def _(m):
    return ordinal(m, "a")


@register("ordmasculine", (0x00BA,), strategy="derivado de o y trazo", deps=("o",), group="7B")
def _(m):
    return ordinal(m, "o")


# --- general punctuation ----------------------------------------------------------

@register("endash", (0x2013,), strategy="trazo", group="7I")
def _(m):
    return letter(m, "M 70 313 L 530 313", keep_y=False, nib=bar_nib(m))


@register("emdash", (0x2014,), strategy="trazo", group="7I")
def _(m):
    return letter(m, "M 66 313 L 534 313", keep_y=False, nib=bar_nib(m))


@register("quotesinglbase", (0x201A,), strategy="compuesto", deps=("comma",), group="7I")
def _(m):
    return Result(components=[("comma", 0, 0)])


@register("quotedblbase", (0x201E,), strategy="compuesto", deps=("quotedblright",), group="7I")
def _(m):
    _, y0, _, _ = strokes.bounds(m.outline("quotedblright"))
    _, c0, _, _ = strokes.bounds(m.outline("comma"))
    return Result(components=[("quotedblright", 0, round(c0 - y0))])


@register("dagger", (0x2020,), strategy="trazo", group="7I")
def _(m):
    return letter(m, "M 300 640 L 300 -120", "M 136 444 L 464 444", keep_y=False)


@register("daggerdbl", (0x2021,), strategy="trazo", group="7I")
def _(m):
    return letter(m, "M 300 640 L 300 -120", "M 136 470 L 464 470", "M 136 106 L 464 106", keep_y=False)


@register("bullet", (0x2022,), strategy="geométrico", group="7I")
def _(m):
    return Result([circle_contour(300, AXIS, m.pick(84, 96, 116))])


@register("perthousand", (0x2030,), strategy="trazo", group="7I")
def _(m):
    nib = m.nib.scaled(.55)  # three rings and their counters must survive Bold
    ring = lambda x, y, r: f"M {x} {y + r} C {x + r * .55} {y + r} {x + r} {y + r * .55} {x + r} {y} " \
                           f"C {x + r} {y - r * .55} {x + r * .55} {y - r} {x} {y - r} " \
                           f"C {x - r * .55} {y - r} {x - r} {y - r * .55} {x - r} {y} " \
                           f"C {x - r} {y + r * .55} {x - r * .55} {y + r} {x} {y + r} Z"
    return letter(m, ring(140, 520, 60), ring(320, 118, 52), ring(500, 118, 52), "M 96 40 L 452 610",
                  keep_y=False, nib=nib)


@register("minute", (0x2032,), strategy="trazo", group="7I")
def _(m):
    return letter(m, "M 336 640 L 276 452", keep_y=False)


@register("second", (0x2033,), strategy="trazo", group="7I")
def _(m):
    return letter(m, "M 266 640 L 206 452", "M 406 640 L 346 452", keep_y=False)


def single_guillemet(m, index):
    contours = [m.outline("guillemotleft" if index == 0 else "guillemotright")[i] for i in (0, 1)]
    # Keep the chevron nearest the cell centre of the approved pair.
    keep = min(contours, key=lambda c: abs((strokes.bounds([c])[0] + strokes.bounds([c])[2]) / 2 - 300))
    x0, _, x1, _ = strokes.bounds([keep])
    return Result(strokes.transform([keep], (1, 0, 0, 1, 300 - (x0 + x1) / 2, 0)))


@register("guilsinglleft", (0x2039,), strategy="derivado de «", deps=("guillemotleft",), group="7I")
def _(m):
    return single_guillemet(m, 0)


@register("guilsinglright", (0x203A,), strategy="derivado de »", deps=("guillemotright",), group="7I")
def _(m):
    return single_guillemet(m, 1)


@register("fraction", (0x2044,), strategy="trazo", group="7I")
def _(m):
    return letter(m, "M 150 -30 L 450 660", keep_y=False, nib=m.nib.scaled(.8))


# --- mathematical operators -------------------------------------------------------

def math(name, code, *parts, nib_scale=1.0, group="7H", strategy="trazo"):
    @register(name, (code,), strategy=strategy, group=group)
    def _(m):
        return letter(m, *parts, keep_y=False, nib=m.nib.scaled(nib_scale) if nib_scale != 1 else None)


def loop(x, y, rx, ry):
    k = .5523
    return (f"M {x} {y + ry} C {x + rx * k} {y + ry} {x + rx} {y + ry * k} {x + rx} {y} "
            f"C {x + rx} {y - ry * k} {x + rx * k} {y - ry} {x} {y - ry} "
            f"C {x - rx * k} {y - ry} {x - rx} {y - ry * k} {x - rx} {y} "
            f"C {x - rx} {y + ry * k} {x - rx * k} {y + ry} {x} {y + ry} Z")


@register("uni2213", (0x2213,), strategy="± aprobado invertido", deps=("plusminus",), group="7H")
def _(m):
    contours = m.outline("plusminus")
    _, y0, _, y1 = strokes.bounds(contours)
    return Result(strokes.transform(contours, (1, 0, 0, -1, 0, y0 + y1)))


math("uni2261", 0x2261, "M 96 450 L 504 450", "M 96 313 L 504 313", "M 96 176 L 504 176", nib_scale=.82)
math("uni221D", 0x221D, "M 520 196 C 440 200 380 256 300 313 C 220 370 182 430 132 430 C 86 430 64 378 64 313",
     "M 520 430 C 440 426 380 370 300 313 C 220 256 182 196 132 196 C 86 196 64 248 64 313")
math("uni221E", 0x221E, "M 52 313 C 52 372 84 422 144 422 C 204 422 244 380 300 313 C 356 246 396 204 456 204 "
     "C 516 204 548 254 548 313", "M 52 313 C 52 254 84 204 144 204 C 204 204 244 246 300 313 "
     "C 356 380 396 422 456 422 C 516 422 548 372 548 313")
math("uni2211", 0x2211, "M 512 640 L 92 640 L 334 280 L 92 -80 L 516 -80", strategy="trazo (mayor que Σ)")
math("uni220F", 0x220F, "M 66 640 L 534 640", "M 164 640 L 164 -80", "M 436 640 L 436 -80")
math("uni222B", 0x222B, "M 460 650 C 440 684 412 700 378 700 C 322 700 300 652 300 570 L 300 50 "
     "C 300 -30 278 -80 222 -80 C 188 -80 160 -64 140 -30")
def integral(x, hook=100):
    inner = max(hook - 32, 46)  # the control stays ahead of the terminal for short hooks
    return (f"M {x + hook} 650 C {x + hook - 12} 684 {x + inner} 700 {x + 42} 700 C {x + 6} 700 {x} 652 {x} 570 "
            f"L {x} 50 C {x} -30 {x - 6} -80 {x - 42} -80 C {x - inner} -80 {x - hook + 12} -64 {x - hook} -30")


# Shorter hooks: with 100 the Bold terminals ran into the neighbouring stem
# (measured gap in Bold with 66: about 35 units).
math("uni222C", 0x222C, integral(190, 66), integral(410, 66), nib_scale=.9)
math("uni222E", 0x222E, "M 460 650 C 440 684 412 700 378 700 C 322 700 300 652 300 570 L 300 50 "
     "C 300 -30 278 -80 222 -80 C 188 -80 160 -64 140 -30", loop(300, 310, 156, 150), nib_scale=.9)
math("partialdiff", 0x2202, "M 150 566 C 196 616 256 640 318 640 C 430 640 492 540 492 372 C 492 160 410 37 290 37 "
     "C 182 37 112 108 112 208 C 112 306 186 376 290 376 C 380 376 448 328 488 256")
math("uni2207", 0x2207, "M 66 593 L 534 593 L 300 37 Z")
math("radical", 0x221A, "M 74 300 L 140 330 L 262 -20 L 404 690 L 536 690")
math("element", 0x2208, "M 486 520 L 330 520 C 198 520 116 432 116 313 C 116 194 198 106 330 106 L 486 106",
     "M 116 313 L 450 313")
math("notelement", 0x2209, "M 486 520 L 330 520 C 198 520 116 432 116 313 C 116 194 198 106 330 106 L 486 106",
     "M 116 313 L 450 313", "M 178 0 L 430 626")
math("suchthat", 0x220B, "M 114 520 L 270 520 C 402 520 484 432 484 313 C 484 194 402 106 270 106 L 114 106",
     "M 484 313 L 150 313")
math("propersubset", 0x2282, "M 492 530 L 330 530 C 196 530 112 438 112 313 C 112 188 196 96 330 96 L 492 96")
math("propersuperset", 0x2283, "M 108 530 L 270 530 C 404 530 488 438 488 313 C 488 188 404 96 270 96 L 108 96")
math("reflexsubset", 0x2286, "M 492 590 L 330 590 C 196 590 112 504 112 390 C 112 276 196 190 330 190 L 492 190",
     "M 112 50 L 492 50")
math("reflexsuperset", 0x2287, "M 108 590 L 270 590 C 404 590 488 504 488 390 C 488 276 404 190 270 190 L 108 190",
     "M 108 50 L 488 50")
math("union", 0x222A, "M 118 540 L 118 282 C 118 160 198 86 300 86 C 402 86 482 160 482 282 L 482 540")
math("intersection", 0x2229, "M 118 86 L 118 344 C 118 466 198 540 300 540 C 402 540 482 466 482 344 L 482 86")
math("emptyset", 0x2205, loop(300, 313, 196, 196), "M 118 50 L 482 576")
math("universal", 0x2200, "M 74 593 L 300 37 L 526 593", "M 168 380 L 432 380")
math("existential", 0x2203, "M 108 593 L 484 593 L 484 37 L 108 37", "M 156 318 L 484 318")
math("uni2204", 0x2204, "M 108 593 L 484 593 L 484 37 L 108 37", "M 156 318 L 484 318", "M 128 -50 L 346 676")
math("logicaland", 0x2227, "M 92 110 L 300 520 L 508 110")
math("logicalor", 0x2228, "M 92 520 L 300 110 L 508 520")
math("angle", 0x2220, "M 482 572 L 106 96 L 520 96")
math("perpendicular", 0x22A5, "M 300 560 L 300 96", "M 86 96 L 514 96")
math("uni2225", 0x2225, "M 226 640 L 226 -20", "M 374 640 L 374 -20")
math("uni2218", 0x2218, loop(300, 313, 78, 78), nib_scale=.75)
math("uni2300", 0x2300, loop(300, 300, 160, 160), "M 108 70 L 492 530", group="7H")


@register("increment", (0x2206,), strategy="compuesto", deps=("Delta",), group="7H", note="mismo dibujo que Δ")
def _(m):
    return Result(components=[("Delta", 0, 0)])


@register("dotmath", (0x22C5,), strategy="compuesto", deps=("periodcentered",), group="7H")
def _(m):
    return Result(components=[("periodcentered", 0, 0)])


def three_dots(m, up):
    dot = m.outline("period")
    x0, y0, x1, y1 = strokes.bounds(dot)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    top, bottom = 470, 150
    places = [(300, top), (150, bottom), (450, bottom)] if up else [(300, bottom), (150, top), (450, top)]
    contours = []
    for x, y in places:
        contours += strokes.transform(dot, (1, 0, 0, 1, x - cx, y - cy))
    return Result(contours)


@register("therefore", (0x2234,), strategy="puntos aprobados", deps=("period",), group="7H")
def _(m):
    return three_dots(m, True)


@register("because", (0x2235,), strategy="puntos aprobados", deps=("period",), group="7H")
def _(m):
    return three_dots(m, False)


RADICAL = "M 74 300 L 140 330 L 262 -20 L 404 690 L 536 690"


def root(m, digit):
    """Radical with a reduced approved digit kept as separate contours."""
    result = letter(m, RADICAL, keep_y=False)
    result.extra = reduced(m, digit, 424, x=124, scale=.4)
    return result


@register("uni221B", (0x221B,), strategy="trazo y 3 reducido", deps=("three",), group="7H")
def _(m):
    return root(m, "three")


@register("uni221C", (0x221C,), strategy="trazo y 4 reducido", deps=("four",), group="7H")
def _(m):
    return root(m, "four")


# --- letterlike and currency --------------------------------------------------------

math("lsquare", 0x2113, "M 168 166 C 268 246 404 380 404 520 C 404 590 372 614 332 614 C 270 614 240 560 240 470 "
     "L 240 152 C 240 80 282 37 342 37 C 382 37 412 52 442 80")


@register("trademark", (0x2122,), strategy="trazo", group="7H")
def _(m):
    return letter(m, "M 44 600 L 236 600", "M 140 600 L 140 330", "M 330 330 L 330 600 L 440 450 L 550 600 L 550 330",
                  keep_y=False, nib=m.nib.scaled(.62))


math("Euro", 0x20AC, "M 506 560 C 466 602 414 622 356 622 C 230 622 148 500 148 316 C 148 132 230 10 356 10 "
     "C 414 10 466 30 506 72", "M 58 386 L 364 386", "M 58 250 L 344 250", nib_scale=.9)
math("uni20B9", 0x20B9, "M 112 593 L 500 593", "M 112 466 L 500 466", "M 176 593 C 330 593 384 556 384 476 "
     "C 384 396 304 352 164 352 L 462 37", nib_scale=.9)
math("uni20BA", 0x20BA, "M 236 640 L 236 37 C 388 37 484 140 494 300", "M 112 330 L 370 432", "M 112 206 L 370 308",
     nib_scale=.9)
math("uni20BD", 0x20BD, "M 168 37 L 168 593 L 352 593 C 452 593 504 538 504 448 C 504 358 452 300 352 300 L 84 300",
     "M 84 166 L 360 166", nib_scale=.9)


@register("uni20A9", (0x20A9,), strategy="W aprobada y trazos", deps=("W",), group="7H")
def _(m):
    return letter(m, m.outline("W"), "M 66 400 L 534 400", "M 66 260 L 534 260", keep_y=False,
                  nib=bar_nib(m).scaled(.85))


@register("uni20BF", (0x20BF,), strategy="trazo", group="7H")
def _(m):
    return letter(m, "M 176 37 L 176 593 L 322 593 C 412 593 460 548 460 472 C 460 396 412 352 322 352 L 176 352",
                  "M 322 352 C 428 352 490 300 490 196 C 490 92 428 37 322 37 L 176 37",
                  # Lighter stubs, far enough apart to stay separate in Bold.
                  *(m.stroke(stub, m.nib.scaled(.7)) for stub in (
                      "M 236 700 L 236 593", "M 392 700 L 392 593", "M 236 37 L 236 -76", "M 392 37 L 392 -76")),
                  keep_y=False)


math("florin", 0x0192, "M 92 -150 C 146 -164 198 -140 220 -58 L 300 520 C 322 620 370 650 424 650 C 452 650 474 642 494 630",
     "M 150 400 L 420 400", group="7H")


# --- arrows ---------------------------------------------------------------------

def arrow(m, angle):
    return strokes.rotate(m.outline("arrowright"), angle, 300, AXIS)


def half(m, contours, keep_right):
    box = rect(300, -400, 900, 1100) if keep_right else rect(-300, -400, 300, 1100)
    return m.intersection(contours, box)


def double_arrow(m, angle):
    both = m.union(half(m, m.outline("arrowright"), True), half(m, m.outline("arrowleft"), False))
    return strokes.rotate(both, angle, 300, AXIS)


def head(m, start=330):
    """The approved arrowhead (right part of →), tip at its own coordinates."""
    return m.intersection(m.outline("arrowright"), rect(start, -400, 900, 1100))


def _arrow(name, code, builder, strategy="derivado de → aprobado"):
    register(name, (code,), strategy=strategy, deps=("arrowright", "arrowleft"), group="7I")(builder)


_arrow("uni2191", 0x2191, lambda m: Result(arrow(m, 90)))
_arrow("uni2193", 0x2193, lambda m: Result(arrow(m, -90)))
_arrow("uni2194", 0x2194, lambda m: arrow_result(double_arrow(m, 0)))
_arrow("uni2195", 0x2195, lambda m: arrow_result(double_arrow(m, 90)))
_arrow("uni2196", 0x2196, lambda m: Result(arrow(m, 135)))
_arrow("uni2197", 0x2197, lambda m: Result(arrow(m, 45)))
_arrow("uni2198", 0x2198, lambda m: Result(arrow(m, -45)))
_arrow("uni2199", 0x2199, lambda m: Result(arrow(m, -135)))
def barred(m, base, bar):
    return arrow_result(m.union(m.outline(base), m.stroke(bar, arrow_nib(m))))


_arrow("uni21A6", 0x21A6, lambda m: barred(m, "arrowright", "M 96 196 L 96 430"))
_arrow("uni21A4", 0x21A4, lambda m: barred(m, "arrowleft", "M 504 196 L 504 430"))
_arrow("uni21E5", 0x21E5, lambda m: barred(m, "arrowright", "M 544 160 L 544 466"))
_arrow("uni21E4", 0x21E4, lambda m: barred(m, "arrowleft", "M 56 160 L 56 466"))


def wave_arrow(m, mirror):
    # Quarter waves of a sine (amplitude 20, wavelength 206): the radius of
    # curvature (about 54) stays above the Bold nib, so the stroke never folds.
    # The approved head keeps its barbs; only its shaft stub (x < 375, inside
    # the neck band) is removed, and the wave arrives level at the neck (x 371).
    wave = ("M 75 293 Q 93.7 293 126.5 313 Q 159.3 333 178 333 Q 196.7 333 229.5 313 Q 262.3 293 281 293 "
            "C 311 293 341 313 371 313 L 470 313")
    barbs = m.difference(head(m), rect(320, 270, 375, 353))
    contours = m.union(m.stroke(wave, arrow_nib(m)), barbs)
    if mirror:
        contours = strokes.transform(contours, (-1, 0, 0, 1, 600, 0))
    return arrow_result(contours)


_arrow("uni219D", 0x219D, lambda m: wave_arrow(m, False), "onda y punta aprobada")
_arrow("uni219C", 0x219C, lambda m: wave_arrow(m, True), "onda y punta aprobada")


def placed_head(m, angle, tip_x, tip_y, start=330):
    """Approved head rotated by ``angle`` with its tip moved to (tip_x, tip_y)."""
    contours = head(m, start)
    x0, y0, x1, y1 = strokes.bounds(contours)
    contours = strokes.transform(contours, (1, 0, 0, 1, -x1, -(y0 + y1) / 2))
    contours = strokes.rotate(contours, angle, 0, 0)
    return strokes.transform(contours, (1, 0, 0, 1, tip_x, tip_y))


def hook_arrow(m, mirror):
    shaft = "M 140 230 L 400 230 C 480 230 524 282 524 352 C 524 422 480 472 400 472 L 340 472"
    contours = m.union(m.stroke(shaft, arrow_nib(m)), placed_head(m, 180, 86, 230))
    if mirror:
        contours = strokes.transform(contours, (-1, 0, 0, 1, 600, 0))
    return arrow_result(contours)


_arrow("uni21A9", 0x21A9, lambda m: hook_arrow(m, False), "trazo y punta aprobada")
_arrow("uni21AA", 0x21AA, lambda m: hook_arrow(m, True), "trazo y punta aprobada")
_arrow("uni21B5", 0x21B5, lambda m: arrow_result(m.union(m.stroke("M 500 610 L 500 230 L 150 230", arrow_nib(m)),
                                                   placed_head(m, 180, 90, 230))), "trazo y punta aprobada")


def arc_path(cx, cy, r, start, end, steps=4):
    """Circular arc from ``start`` to ``end`` degrees (counter-clockwise if end > start)."""
    import math as _m
    span = _m.radians(end - start) / steps
    k = 4 / 3 * _m.tan(span / 4)
    a = _m.radians(start)
    text = f"M {cx + r * _m.cos(a):.1f} {cy + r * _m.sin(a):.1f}"
    for _ in range(steps):
        b = a + span
        p1 = (cx + r * (_m.cos(a) - k * _m.sin(a)), cy + r * (_m.sin(a) + k * _m.cos(a)))
        p2 = (cx + r * (_m.cos(b) + k * _m.sin(b)), cy + r * (_m.sin(b) - k * _m.cos(b)))
        p3 = (cx + r * _m.cos(b), cy + r * _m.sin(b))
        text += f" C {p1[0]:.1f} {p1[1]:.1f} {p2[0]:.1f} {p2[1]:.1f} {p3[0]:.1f} {p3[1]:.1f}"
        a = b
    return text


def circle_arrow(m, clockwise):
    """Open circle (gap at the top) whose end carries the approved head."""
    import math as _m
    end, radius, centre = 72, 168, AXIS - 20
    arc = arc_path(300, centre, radius, 150, 360 + end, steps=5)
    a = _m.radians(end)
    direction = 180  # the head points left over the gap at the top
    tip = (300 + radius * _m.cos(a) - 36, centre + radius * _m.sin(a))
    contours = m.union(m.stroke(arc, arrow_nib(m)), placed_head(m, direction, *tip, start=380))
    if clockwise:
        contours = strokes.transform(contours, (-1, 0, 0, 1, 600, 0))
    return arrow_result(contours)


_arrow("uni21BA", 0x21BA, lambda m: circle_arrow(m, False), "trazo y punta aprobada")
_arrow("uni21BB", 0x21BB, lambda m: circle_arrow(m, True), "trazo y punta aprobada")


def paired(m, first, second):
    small = lambda name: strokes.embolden(strokes.transform(m.outline(name), (.72, 0, 0, .72, 84, 88)), boost(m))
    top = strokes.transform(small(first), (1, 0, 0, 1, 0, 126))
    bottom = strokes.transform(small(second), (1, 0, 0, 1, 0, -126))
    return Result(top + bottom)


_arrow("uni21C4", 0x21C4, lambda m: paired(m, "arrowright", "arrowleft"))
_arrow("uni21C6", 0x21C6, lambda m: paired(m, "arrowleft", "arrowright"))

# Same height as the approved → (155..471): chevron of ±158, rails at ±80.
DOUBLE_RIGHT = ("M 76 393 L 452 393", "M 76 233 L 452 233", "M 370 471 L 528 313 L 370 155")
DOUBLE_BOTH = ("M 150 393 L 450 393", "M 150 233 L 450 233", "M 382 471 L 540 313 L 382 155",
               "M 218 471 L 60 313 L 218 155")


def double(m, parts, angle):
    return arrow_result(strokes.rotate(m.union(*(m.stroke(p, arrow_nib(m)) for p in parts)), angle, 300, AXIS))


for _name, _code, _parts, _angle in (("arrowdblright", 0x21D2, DOUBLE_RIGHT, 0),
                                     ("arrowdblleft", 0x21D0, DOUBLE_RIGHT, 180),
                                     ("arrowdblup", 0x21D1, DOUBLE_RIGHT, 90),
                                     ("arrowdbldown", 0x21D3, DOUBLE_RIGHT, -90),
                                     ("arrowdblboth", 0x21D4, DOUBLE_BOTH, 0),
                                     ("uni21D5", 0x21D5, DOUBLE_BOTH, 90)):
    register(_name, (_code,), strategy="trazo (carriles como =>)", group="7I")(
        lambda m, p=_parts, a=_angle: double(m, p, a))


# --- geometric shapes and dingbats ---------------------------------------------------

def filled(name, code, contours, note=""):
    register(name, (code,), strategy="geométrico", wght="invariante", group="7I", note=note)(
        lambda m: Result([list(c) for c in contours]))


def outlined(name, code, text):
    register(name, (code,), strategy="trazo geométrico", group="7I")(
        lambda m: letter(m, text, keep_y=False, nib=m.nib.scaled(.82)))


def closed(*points):
    first, *rest = points
    return f"M {first[0]} {first[1]} " + " ".join(f"L {x} {y}" for x, y in rest) + " Z"


SQUARE = ((80, 93), (80, 533), (520, 533), (520, 93))
SMALL_SQUARE = ((180, 193), (180, 433), (420, 433), (420, 193))
UP = ((70, 100), (300, 530), (530, 100))
DOWN = ((70, 526), (530, 526), (300, 96))
RIGHT = ((96, 83), (96, 543), (520, 313))
LEFT = ((504, 83), (504, 543), (80, 313))
SMALL_RIGHT = ((196, 193), (196, 433), (420, 313))
SMALL_LEFT = ((404, 193), (404, 433), (180, 313))
DIAMOND = ((300, 573), (540, 313), (300, 53), (60, 313))

filled("uni25A0", 0x25A0, polygon(*SQUARE))
outlined("uni25A1", 0x25A1, closed(*((x + (40 if x < 300 else -40), y + (40 if y < 313 else -40)) for x, y in SQUARE)))
filled("uni25AA", 0x25AA, polygon(*SMALL_SQUARE))
outlined("uni25AB", 0x25AB, closed(*((x + (36 if x < 300 else -36), y + (36 if y < 313 else -36))
                                     for x, y in SMALL_SQUARE)))
filled("uni25B2", 0x25B2, polygon(*UP))
outlined("uni25B3", 0x25B3, closed((122, 140), (300, 474), (478, 140)))
filled("uni25B6", 0x25B6, polygon(*RIGHT))
filled("uni25B8", 0x25B8, polygon(*SMALL_RIGHT))
filled("uni25BC", 0x25BC, polygon(*DOWN))
outlined("uni25BD", 0x25BD, closed((122, 486), (478, 486), (300, 152)))
filled("uni25C0", 0x25C0, polygon(*LEFT))
filled("uni25C2", 0x25C2, polygon(*SMALL_LEFT))
filled("uni25C6", 0x25C6, polygon(*DIAMOND))
outlined("uni25C7", 0x25C7, closed((300, 530), (496, 313), (300, 96), (104, 313)))
outlined("uni25CB", 0x25CB, loop(300, 313, 192, 192))
filled("uni25CF", 0x25CF, [circle_contour(300, 313, 230, 16)])
outlined("uni25E6", 0x25E6, loop(300, 313, 82, 82))


@register("uni25C9", (0x25C9,), strategy="trazo geométrico", group="7I")
def _(m):
    return letter(m, loop(300, 313, 192, 192), [circle_contour(300, 313, 96, 12)], keep_y=False,
                  nib=m.nib.scaled(.82))


def check(m, factor, text):
    return letter(m, text, keep_y=False, nib=m.nib.scaled(factor))


CHECK = "M 92 334 L 236 136 C 330 290 410 420 520 566"
CROSS = ("M 122 524 L 488 100", "M 130 104 L 480 536")
register("uni2713", (0x2713,), strategy="trazo", group="7I")(lambda m: check(m, 1, CHECK))
register("uni2714", (0x2714,), strategy="trazo grueso", group="7I")(lambda m: check(m, 1.6, CHECK))
register("uni2717", (0x2717,), strategy="trazo", group="7I")(lambda m: letter(m, *CROSS, keep_y=False))
register("uni2718", (0x2718,), strategy="trazo grueso", group="7I")(lambda m: letter(m, *CROSS, keep_y=False,
                                                                                      nib=m.nib.scaled(1.6)))
register("uni276E", (0x276E,), strategy="trazo grueso", group="7I")(
    lambda m: letter(m, "M 432 566 L 178 313 L 432 60", keep_y=False, nib=m.nib.scaled(1.7)))
register("uni276F", (0x276F,), strategy="trazo grueso", group="7I")(
    lambda m: letter(m, "M 168 566 L 422 313 L 168 60", keep_y=False, nib=m.nib.scaled(1.7)))


@register("uniFFFD", (0xFFFD,), strategy="rombo y ? aprobado", deps=("question",), group="7I")
def _(m):
    mark = strokes.embolden(strokes.transform(m.outline("question"), (.62, 0, 0, .62, 0, 0)), boost(m))
    x0, y0, x1, y1 = strokes.bounds(mark)
    mark = strokes.transform(mark, (1, 0, 0, 1, 300 - (x0 + x1) / 2, 313 - (y0 + y1) / 2))
    return Result(m.difference(polygon(*((300, 620), (580, 313), (300, 6), (20, 313))), mark))
