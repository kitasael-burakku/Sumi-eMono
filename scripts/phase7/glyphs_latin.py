"""Latin-1 Supplement and Latin Extended-A (7B, 7C).

Precomposed letters are generated from their canonical decomposition in UCD
16.0.0, with the same substitutions that ``ccmp`` applies to NFD text, so the
components of a precomposed glyph and the positions produced by GPOS for its
NFD sequence coincide. Letters without a canonical decomposition are drawn:
where possible from the approved outlines (O, o, D, d, H, h, L, l, T, t, k, p,
N, n...) plus strokes of the calibrated nib, otherwise from a skeleton.
"""
import unicodedata

from phase7 import strokes
from phase7.context import REGISTRY, Result, UNICODE_ADDITIONS, existing, register
from phase7.repertoire import glyph_name, target_codepoints

MARKS = {
    0x0300: "gravecomb", 0x0301: "acutecomb", 0x0302: "uni0302", 0x0303: "tildecomb", 0x0304: "uni0304",
    0x0306: "uni0306", 0x0307: "uni0307", 0x0308: "uni0308", 0x030A: "uni030A", 0x030B: "uni030B",
    0x030C: "uni030C", 0x0312: "uni0312", 0x0326: "uni0326", 0x0327: "uni0327", 0x0328: "uni0328",
    0x0344: "uni0344",
}
TOP_MARKS = {"gravecomb", "acutecomb", "uni0302", "tildecomb", "uni0304", "uni0306", "uni0307", "uni0308",
             "uni030A", "uni030B", "uni030C", "uni0312", "tonoscomb", "uni0344"}
DOTLESS = {"i": "i.dotless", "j": "j.dotless", "iogonek": "iogonek.dotless"}
COMMA_BASES = {"G", "K", "L", "N", "R", "k", "l", "n", "r"}
CARON_BASES = {"d", "l", "t", "L"}


def names():
    return existing()


def decomposition(cp):
    """Base glyph and mark glyphs drawn for a precomposed character."""
    text = unicodedata.normalize("NFD", chr(cp))
    if len(text) < 2 or any(ord(c) not in MARKS for c in text[1:]):
        return None
    base = glyph_name(ord(text[0]), names())
    marks = [MARKS[ord(c)] for c in text[1:]]
    return substitute(base, marks)


def substitute(base, marks):
    """Apply the ccmp substitutions of the 0.007 features."""
    from phase7.glyphs_greek import GREEK_BASES
    if base in DOTLESS and any(mark in TOP_MARKS for mark in marks):
        base = DOTLESS[base]
    if base in COMMA_BASES:
        marks = ["uni0326" if mark == "uni0327" else mark for mark in marks]
    if base == "g":
        marks = ["uni0312" if mark == "uni0327" else mark for mark in marks]
    if base in CARON_BASES:
        marks = ["caroncomb.alt" if mark == "uni030C" else mark for mark in marks]
    if base in GREEK_BASES:
        if base[0].islower():
            marks = ["tonoscomb" if mark == "acutecomb" else mark for mark in marks]
            if marks[-2:] == ["uni0308", "tonoscomb"]:
                marks = marks[:-2] + ["uni0344"]
        else:
            marks = ["tonos.case" if mark == "acutecomb" else mark for mark in marks]
    return base, marks


def assemble(m, base, marks):
    components = [(base, 0, 0)]
    anchors = {k: v for k, v in m.anchors(base).items() if not k.startswith("_")}
    for mark in marks:
        mark_anchors = m.anchors(mark)
        (attach,) = [k[1:] for k in mark_anchors if k.startswith("_")]
        ax, ay = anchors[attach]
        mx, my = mark_anchors["_" + attach]
        dx, dy = ax - mx, ay - my
        components.append((mark, dx, dy))
        if attach in mark_anchors:
            x, y = mark_anchors[attach]
            anchors[attach] = (x + dx, y + dy)
    return Result(components=components, anchors=anchors, width=m.width(base))


# Precomposed glyphs moved left as a whole in some masters (7K.1, option A
# approved by the author): (Light, Regular, Bold) shift in units; Medium and
# SemiBold interpolate (-15, -30). The base and the mark keep their drawing and
# their relative position; the anchors move with them. GPOS cannot move the
# base of the decomposed sequence, so a ccmp ligature composes it into this
# glyph (phase7.features.shifted_ligatures).
COMPOSITE_SHIFT = {"dcaron": (0, 0, 45)}


def shifted(m, name, result):
    dx = -m.pick(*COMPOSITE_SHIFT[name])
    if not dx:
        return result
    result.components = [(base, x + dx, y, *rest) for base, x, y, *rest in result.components]
    result.anchors = {k: (x + dx, y) for k, (x, y) in result.anchors.items()}
    return result


def register_composites(greek=False):
    for cp, phase in target_codepoints().items():
        if cp in names() or (0x0370 <= cp <= 0x03FF) != greek:
            continue
        parts = decomposition(cp)
        if parts is None:
            continue
        base, marks = parts
        name = glyph_name(cp, names())
        if name in REGISTRY:
            continue

        def build(m, base=base, marks=marks, name=name):
            result = assemble(m, base, marks)
            return shifted(m, name, result) if name in COMPOSITE_SHIFT else result

        register(name, (cp,), strategy="compuesto", deps=(base, *marks), group=phase,
                 note="descomposición canónica")(build)


# --- helpers for drawn letters ------------------------------------------------

def letter(m, *parts, keep_y=True, anchors=None, nib=None):
    """Union of skeleton strings (stroked) and point contours."""
    paths = [m.stroke(p, nib) if isinstance(p, str) else p for p in parts]
    factor = nib.hx / m.nib.hx if nib is not None else 1.0
    return Result(m.union(*paths), anchors=anchors or {}, keep_y=keep_y, derive=factor)


def top_anchor(m, x, height):
    """Top anchor at the cap (664) or x-height (531) level."""
    return {"top": (x, {"cap": 664, "x": 531, "asc": 683}[height])}


def with_bar(m, name, bar, anchors=None, nib=None):
    return letter(m, m.outline(name), bar, keep_y=False, nib=nib,
                  anchors=anchors if anchors is not None else
                  {k: v for k, v in m.anchors(name).items() if not k.startswith("_")})


# --- Latin-1 letters -----------------------------------------------------------

@register("AE", (0x00C6,), strategy="trazo", group="7B")
def _(m):
    return letter(m, "M 46 37 L 272 593", "M 300 593 L 300 37", "M 300 593 L 540 593",
                  "M 300 322 L 512 322", "M 300 37 L 546 37", "M 128 236 L 300 236",
                  anchors=top_anchor(m, 300, "cap"))


@register("ae", (0x00E6,), strategy="trazo", group="7B")
def _(m):
    return letter(m, "M 290 300 C 290 395 240 433 178 433 C 108 433 64 360 64 232 C 64 110 110 37 172 37 "
                     "C 230 37 270 80 290 140",
                  "M 290 410 L 290 37",
                  "M 290 245 L 546 245 C 546 372 490 433 420 433 C 340 433 292 360 290 245 "
                  "C 290 110 340 37 425 37 C 478 37 516 60 542 98",
                  anchors=top_anchor(m, 300, "x"))


@register("Oslash", (0x00D8,), strategy="O aprobada y trazo", deps=("O",), group="7B")
def _(m):
    return with_bar(m, "O", "M 92 -38 L 508 676")


@register("oslash", (0x00F8,), strategy="o aprobada y trazo", deps=("o",), group="7B")
def _(m):
    return with_bar(m, "o", "M 104 -34 L 496 514")


@register("Eth", (0x00D0,), strategy="D aprobada y trazo", deps=("D",), group="7B")
def _(m):
    return with_bar(m, "D", "M 72 318 L 262 318")


@register("Thorn", (0x00DE,), strategy="trazo", group="7B")
def _(m):
    return letter(m, "M 128 593 L 128 37",
                  "M 128 470 L 318 470 C 430 470 494 412 494 322 C 494 232 430 170 318 170 L 128 170",
                  anchors=top_anchor(m, 300, "cap"))


@register("thorn", (0x00FE,), strategy="p aprobada y trazo", deps=("p",), group="7B")
def _(m):
    return letter(m, m.outline("p"), "M 132 300 L 132 614", keep_y=False, anchors=top_anchor(m, 300, "asc"))


@register("germandbls", (0x00DF,), strategy="trazo", group="7B")
def _(m):
    return letter(m, "M 116 37 L 116 470 C 116 590 190 614 282 614 C 392 614 450 566 450 494 "
                     "C 450 430 404 392 336 384 C 446 374 508 312 508 220 C 508 104 434 37 330 37 "
                     "C 310 37 294 40 280 46",
                  anchors=top_anchor(m, 300, "asc"))


@register("eth", (0x00F0,), strategy="trazo", group="7B")
def _(m):
    return letter(m, "M 300 384 C 410 384 484 310 484 210 C 484 102 410 37 300 37 C 190 37 116 102 116 210 "
                     "C 116 310 190 384 300 384 Z",
                  "M 470 280 C 470 430 400 560 272 640",
                  "M 230 506 L 428 590",
                  anchors=top_anchor(m, 300, "asc"))


# --- Latin Extended-A letters ---------------------------------------------------

@register("Dcroat", (0x0110,), strategy="compuesto", deps=("Eth",), group="7C", note="mismo dibujo que Ð")
def _(m):
    return Result(components=[("Eth", 0, 0)], anchors=dict(m.anchors("Eth")))


@register("dcroat", (0x0111,), strategy="d aprobada y trazo", deps=("d",), group="7C")
def _(m):
    return with_bar(m, "d", "M 316 562 L 528 562")


@register("Hbar", (0x0126,), strategy="H aprobada y trazo", deps=("H",), group="7C")
def _(m):
    return with_bar(m, "H", "M 72 508 L 528 508")


@register("hbar", (0x0127,), strategy="h aprobada y trazo", deps=("h",), group="7C")
def _(m):
    return with_bar(m, "h", "M 72 560 L 262 560")


@register("Lslash", (0x0141,), strategy="L aprobada y trazo", deps=("L",), group="7C")
def _(m):
    return with_bar(m, "L", "M 56 246 L 296 410")


@register("lslash", (0x0142,), strategy="l aprobada y trazo", deps=("l",), group="7C")
def _(m):
    return with_bar(m, "l", "M 152 270 L 408 440")


@register("Tbar", (0x0166,), strategy="T aprobada y trazo", deps=("T",), group="7C")
def _(m):
    return with_bar(m, "T", "M 168 318 L 436 318")


@register("tbar", (0x0167,), strategy="t aprobada y trazo", deps=("t",), group="7C")
def _(m):
    return with_bar(m, "t", "M 120 238 L 380 238")


@register("kgreenlandic", (0x0138,), strategy="k aprobada recortada a la altura x", deps=("k",), group="7C")
def _(m):
    body = m.intersection(m.outline("k"), [[(-50, -50, "line"), (-50, 380, "line"), (700, 380, "line"),
                                            (700, -50, "line")]])
    return letter(m, body, "M 142 300 L 142 433", keep_y=False, anchors=top_anchor(m, 300, "x"))


@register("Eng", (0x014A,), strategy="N aprobada y trazo", deps=("N",), group="7C")
def _(m):
    return with_bar(m, "N", "M 474 90 L 474 -70 C 474 -142 432 -176 352 -176")


@register("eng", (0x014B,), strategy="n aprobada y trazo", deps=("n",), group="7C")
def _(m):
    return with_bar(m, "n", "M 466 90 L 466 -84 C 466 -136 428 -162 344 -162")


@register("OE", (0x0152,), strategy="trazo", group="7C")
def _(m):
    return letter(m, "M 318 588 C 300 592 290 593 272 593 C 140 593 62 480 62 315 C 62 150 140 37 272 37 "
                     "C 290 37 300 38 318 42",
                  "M 318 593 L 318 37", "M 318 593 L 548 593", "M 318 322 L 520 322", "M 318 37 L 552 37",
                  anchors=top_anchor(m, 300, "cap"))


@register("oe", (0x0153,), strategy="trazo", group="7C")
def _(m):
    return letter(m, "M 178 433 C 250 433 296 360 296 235 C 296 110 250 37 178 37 C 106 37 60 110 60 235 "
                     "C 60 360 106 433 178 433 Z",
                  "M 296 245 L 546 245 C 546 372 490 433 420 433 C 340 433 296 360 296 245 "
                  "C 296 110 340 37 425 37 C 478 37 516 60 542 98",
                  anchors=top_anchor(m, 300, "x"))


@register("longs", (0x017F,), strategy="trazo", group="7C")
def _(m):
    return letter(m, "M 240 37 L 240 470 C 240 580 290 614 376 614 C 416 614 446 606 470 590",
                  anchors=top_anchor(m, 330, "asc"))


@register("IJ", (0x0132,), strategy="trazo", group="7C")
def _(m):
    return letter(m, "M 120 593 L 120 37", "M 462 593 L 462 176 C 462 80 412 32 338 32 C 302 32 280 42 262 58",
                  anchors=top_anchor(m, 300, "cap"))


@register("ij", (0x0133,), strategy="trazo y puntos aprobados de i", deps=("i",), group="7C")
def _(m):
    dot = m.outline("i")[0]
    x0, _, x1, _ = strokes.bounds([dot])
    centre = (x0 + x1) / 2
    left = strokes.transform([dot], (1, 0, 0, 1, 168 - centre, 0))
    right = strokes.transform([dot], (1, 0, 0, 1, 420 - centre, 0))
    return letter(m, "M 168 433 L 168 37", "M 420 433 L 420 -90 C 420 -140 388 -162 330 -162 "
                                           "C 300 -162 276 -156 256 -146", left, right,
                  keep_y=False, anchors=top_anchor(m, 300, "x"))


@register("Ldot", (0x013F,), strategy="compuesto (equivalencia de compatibilidad)", deps=("L", "periodcentered"),
          group="7C")
def _(m):
    return Result(components=[("L", 0, 0), ("periodcentered", 70, 0)], anchors=dict(m.anchors("L")))


@register("ldot", (0x0140,), strategy="compuesto (equivalencia de compatibilidad)", deps=("l", "periodcentered"),
          group="7C")
def _(m):
    return Result(components=[("l", -40, 0), ("periodcentered", 150, 0)],
                  anchors={k: (x - 40, y) for k, (x, y) in m.anchors("l").items()})


@register("napostrophe", (0x0149,), strategy="compuesto (equivalencia de compatibilidad)",
          deps=("quoteright", "n"), group="7C")
def _(m):
    return Result(components=[("quoteright", -215, 0), ("n", 62, 0)],
                  anchors={k: (x + 62, y) for k, (x, y) in m.anchors("n").items()})


@register("iogonek.dotless", strategy="compuesto", deps=("i.dotless", "uni0328"), group="7C",
          note="į sin punto ante una marca superior (ccmp)")
def _(m):
    base = {**m.anchors("i.dotless"), "ogonek": m.anchors("i")["ogonek"], "bottom": m.anchors("i")["bottom"]}
    ax, ay = base["ogonek"]
    return Result(components=[("i.dotless", 0, 0), ("uni0328", ax, ay)],
                  anchors={k: v for k, v in base.items() if k in ("top", "bottom")})


UNICODE_ADDITIONS["i.dotless"] = (0x0131,)


# --- Latin-1 symbols -------------------------------------------------------------

@register("nbspace", (0x00A0,), strategy="vacío", wght="sin tinta", group="7B")
def _(m):
    return Result()


@register("softhyphen", (0x00AD,), strategy="compuesto", deps=("hyphen",), group="7B",
          note="guion condicional: HarfBuzz lo oculta salvo al cortar la línea")
def _(m):
    return Result(components=[("hyphen", 0, 0)])


@register("micro", (0x00B5,), strategy="compuesto", deps=("mu",), group="7B", note="mismo dibujo que μ")
def _(m):
    return Result(components=[("mu", 0, 0)], anchors=dict(m.anchors("mu")))


@register("cent", (0x00A2,), strategy="c aprobada y trazo", deps=("c",), group="7B")
def _(m):
    return letter(m, m.outline("c"), "M 300 -76 L 300 556", keep_y=False, nib=m.nib.scaled(.8))


@register("sterling", (0x00A3,), strategy="trazo", group="7B")
def _(m):
    return letter(m, "M 488 37 L 104 37 C 160 86 196 150 196 236 L 196 410 C 196 532 262 594 356 594 "
                     "C 420 594 462 566 486 524",
                  "M 96 322 L 380 322", keep_y=False)


@register("currency", (0x00A4,), strategy="trazo", group="7B")
def _(m):
    return letter(m, "M 300 456 C 380 456 440 396 440 316 C 440 236 380 176 300 176 C 220 176 160 236 160 316 "
                     "C 160 396 220 456 300 456 Z",
                  "M 84 532 L 172 444", "M 516 532 L 428 444", "M 84 100 L 172 188", "M 516 100 L 428 188",
                  keep_y=False, nib=m.nib.scaled(.85))


@register("yen", (0x00A5,), strategy="Y aprobada y trazos", deps=("Y",), group="7B")
def _(m):
    return letter(m, m.outline("Y"), "M 150 262 L 450 262", "M 150 132 L 450 132", keep_y=False,
                  nib=m.nib.scaled(.9))


@register("brokenbar", (0x00A6,), strategy="trazo", group="7B")
def _(m):
    return letter(m, "M 300 -78 L 300 236", "M 300 390 L 300 666", keep_y=False)


@register("section", (0x00A7,), strategy="trazo", group="7B")
def _(m):
    return letter(m, "M 438 590 C 410 626 366 642 312 642 C 228 642 176 600 176 540 C 176 420 430 442 430 318 "
                     "C 430 270 400 238 352 222",
                  "M 162 70 C 190 34 234 18 288 18 C 372 18 424 60 424 120 C 424 240 170 218 170 342 "
                  "C 170 390 200 422 248 438", keep_y=False)


def enclosed(m, inner):
    ring = "M 300 594 C 448 594 548 480 548 316 C 548 152 448 38 300 38 C 152 38 52 152 52 316 " \
           "C 52 480 152 594 300 594 Z"
    return letter(m, ring, *inner, keep_y=False, nib=m.nib.scaled(.62))


@register("copyright", (0x00A9,), strategy="trazo", group="7B")
def _(m):
    return enclosed(m, ["M 392 404 C 372 438 340 456 304 456 C 236 456 190 398 190 316 C 190 234 236 176 304 176 "
                        "C 340 176 372 194 392 228"])


@register("registered", (0x00AE,), strategy="trazo", group="7B")
def _(m):
    return enclosed(m, ["M 220 176 L 220 456 L 318 456 C 370 456 402 428 402 384 C 402 340 370 312 318 312 "
                        "L 220 312", "M 300 312 L 398 176"])


@register("logicalnot", (0x00AC,), strategy="trazo", group="7B")
def _(m):
    return letter(m, "M 92 382 L 508 382 L 508 220", keep_y=False)


@register("degree", (0x00B0,), strategy="trazo", group="7B")
def _(m):
    return letter(m, "M 300 640 C 350 640 384 606 384 556 C 384 506 350 472 300 472 C 250 472 216 506 216 556 "
                     "C 216 606 250 640 300 640 Z", keep_y=False, nib=m.nib.scaled(.8))


@register("paragraph", (0x00B6,), strategy="trazo y relleno", group="7B")
def _(m):
    outline = "M 308 593 L 240 593 C 150 593 120 530 120 462 C 120 394 150 331 240 331 L 308 331"
    # The fill runs against the skeleton so that the union keeps the bowl solid.
    bowl = strokes.fill_path("M 308 331 L 240 331 C 150 331 120 394 120 462 C 120 530 150 593 240 593 L 308 593 Z")
    return letter(m, bowl, outline, "M 308 593 L 308 -100", "M 474 593 L 474 -100", "M 308 593 L 500 593",
                  keep_y=False)


@register("onequarter", (0x00BC,), strategy="cifras aprobadas reducidas y barra", deps=("one", "four"), group="7B")
def _(m):
    return fraction(m, "onesuperior", "uni2084")


@register("onehalf", (0x00BD,), strategy="cifras aprobadas reducidas y barra", deps=("one", "two"), group="7B")
def _(m):
    return fraction(m, "onesuperior", "uni2082")


@register("threequarters", (0x00BE,), strategy="cifras aprobadas reducidas y barra", deps=("three", "four"),
          group="7B")
def _(m):
    return fraction(m, "threesuperior", "uni2084")


FRACTION_SLASH = "M 196 -10 L 404 640"


def fraction(m, numerator, denominator):
    """Vulgar fraction: approved digits reduced to 44 % on both sides of a slash.

    The digits are separate contours (compatible by construction); the slash
    is a stroke. Nothing overlaps in any master.
    """
    from phase7.glyphs_symbols import reduced
    digits = {"onesuperior": "one", "threesuperior": "three", "uni2082": "two", "uni2084": "four"}
    top = reduced(m, digits[numerator], 356, x=148, scale=.44)
    bottom = reduced(m, digits[denominator], 0, x=452, scale=.44)
    result = letter(m, FRACTION_SLASH, keep_y=False, nib=m.nib.scaled(.8))
    result.extra = top + bottom
    return result


register_composites()
