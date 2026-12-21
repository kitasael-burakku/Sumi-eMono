"""Glifos dibujados de la fase 10: ``∅`` (E1) y la ampliación 10G.

Todos se dibujan con el kit de trazos de la fase 7 (esqueleto y plumilla de
cada maestro) o se componen con glifos aprobados; ninguno copia contornos
ajenos. Las uniones se hacen compatibles con el armonizador de la fase 7.

* **E1 · ∅.** Círculo redondo que ocupa casi toda la celda a lo ancho (más
  ancho que ``Ø``, ``ø`` y ``0``), más bajo que ``Ø`` y más alto que ``ø``
  (centro 290), con una diagonal empinada (72°, frente a ~56° de ``Ø``/``ø``)
  que sale por los dos lados. Los parámetros se eligieron midiendo la
  diferencia rasterizada con ``Ø``, ``ø`` y ``0`` a 9 y 14 pt en Regular y Bold
  (barrido en ``docs/FASE-10.md``, medida en ``phase10.distinction``): todas superan las de 0.009.
* **Latín:** ``Ș ș Ț ț`` (coma inferior aprobada U+0326 en el ancla
  ``bottom``), ``ẞ`` (mayúscula de techo plano, distinta de ``ß``), ``₴``,
  ``₱`` y ``―`` (U+2015, el dibujo de la raya).
* **Powerline no entra en la familia original.** Son puntos de código de uso
  privado (U+E0A0…): la regla de la fase 7 excluye el uso privado de la
  familia original y la variante Nerd 0.008 ya los da, con la continuidad
  aprobada por la autora. Añadirlos aquí crearía conflictos con esos iconos.
* **Símbolos de terminal y teclado:** ``␣ ⌃ ⇧ ⌫ ⌦ ⏎ ⎋ ⏻ ⌘ ⌥``.
"""
from math import cos, pi, sin

from phase7 import strokes
from phase7.context import Result
from phase7.glyphs_symbols import loop
from phase10.drawing import Glyph, Master


def union(m, *parts, nib=None, fill=()):
    import pathops
    path = pathops.Path()
    for part in parts:
        if isinstance(part, str):
            strokes.stroke_path(part, nib or m.nib, path)
        else:
            strokes.contours_to_path(part, path)
    for text in fill:
        strokes.fill_path(text, path)
    strokes.union(path)
    return strokes.path_contours(path)


def drawn(contours, keep_y=False, nib_factor=1.0, anchors=None):
    return Result(contours, anchors=anchors or {}, keep_y=keep_y, derive=nib_factor)


def arc(cx, cy, r, start, end, steps=4):
    """Arco de circunferencia como esqueleto (grados, sentido antihorario)."""
    k = (end - start) / steps
    parts = []
    for i in range(steps):
        a0, a1 = (start + i * k) * pi / 180, (start + (i + 1) * k) * pi / 180
        h = 4 / 3 * (1 - cos((a1 - a0) / 2)) / sin((a1 - a0) / 2) * r
        p0 = (cx + r * cos(a0), cy + r * sin(a0))
        p3 = (cx + r * cos(a1), cy + r * sin(a1))
        c1 = (p0[0] - h * sin(a0), p0[1] + h * cos(a0))
        c2 = (p3[0] + h * sin(a1), p3[1] - h * cos(a1))
        if not parts:
            parts.append(f"M {p0[0]:.1f} {p0[1]:.1f}")
        parts.append(f"C {c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p3[0]:.1f} {p3[1]:.1f}")
    return " ".join(parts)


# ---------------------------------------------------------------------------
# Glifos dibujados: nombre -> (códigos, builder(m) -> Result, wght)

DRAWN = {}


def register(name, codes, wght="variable"):
    def decorator(builder):
        DRAWN[name] = (tuple(codes), builder, wght)
        return builder
    return decorator


@register("emptyset", (0x2205,))
def _(m):
    return drawn(union(m, loop(300, 290, 245, 245), "M 206 0 L 394 580"))


@register("uni1E9E", (0x1E9E,))
def _(m):
    # ẞ de techo plano: asta, techo, diagonal al centro y panza inferior.
    return drawn(union(m, "M 132 37 L 132 470 C 132 556 178 593 262 593 L 470 593 L 318 378",
                       "M 318 378 C 432 378 492 316 492 206 C 492 94 428 37 326 37 C 284 37 248 44 214 58"),
                 keep_y=True, anchors={"top": (300, 664), "bottom": (300, 0)})


@register("uni20B4", (0x20B4,))
def _(m):
    # ₴: la S aprobada con dos barras horizontales.
    nib = m.nib.scaled(.85)
    return drawn(union(m, m.outline("S"), "M 70 396 L 530 396", "M 70 236 L 530 236", nib=nib), nib_factor=.85)


@register("uni20B1", (0x20B1,))
def _(m):
    # ₱: P trazada (asta y panza) y dos barras que cruzan el asta y la panza.
    # Con la P manuscrita y barras, el Bold derivado se solapaba: todo trazado
    # da la misma topología en los tres maestros. La panza baja hasta 285 y las
    # barras son finas (0,6 del plumín) para que los tres huecos de la panza
    # midan lo mismo (≈25 unidades en Bold, ≈48 en Regular); con huecos de
    # 1–9 unidades FontForge veía autointersecciones tras cuantizar.
    bars = union(m, "M 40 485 L 552 485", "M 40 395 L 552 395", nib=m.nib.scaled(.6))
    return drawn(union(m, "M 146 37 L 146 593 L 300 593 C 424 593 480 530 480 439 C 480 348 424 285 300 285 "
                          "L 146 285", bars), keep_y=True)


# --- Símbolos de terminal y teclado -------------------------------------------

@register("uni2423", (0x2423,))
def _(m):
    return drawn(union(m, "M 86 150 L 86 30 L 514 30 L 514 150"))


@register("uni2303", (0x2303,))
def _(m):
    return drawn(union(m, "M 110 330 L 300 560 L 490 330"))


@register("uni21E7", (0x21E7,))
def _(m):
    nib = m.nib.scaled(.8)
    return drawn(union(m, "M 300 600 L 530 350 L 404 350 L 404 40 L 196 40 L 196 350 L 70 350 Z", nib=nib),
                 nib_factor=.8)


def _erase(m, right):
    nib = m.nib.scaled(.75)
    outline = "M 36 313 L 196 530 L 560 530 L 560 96 L 196 96 Z"
    cross = ("M 316 238 L 444 388", "M 316 388 L 444 238")
    contours = union(m, outline, *cross, nib=nib)
    if right:
        contours = strokes.transform(contours, (-1, 0, 0, 1, 600, 0))
    return drawn(contours, nib_factor=.75)


register("uni232B", (0x232B,))(lambda m: _erase(m, False))
register("uni2326", (0x2326,))(lambda m: _erase(m, True))


@register("uni23CE", (0x23CE,))
def _(m):
    return drawn(union(m, "M 500 580 L 500 250 L 110 250", "M 236 380 L 110 250 L 236 120"))


@register("uni238B", (0x238B,))
def _(m):
    # ⎋: circunferencia abierta arriba a la izquierda y flecha hacia esa abertura.
    return drawn(union(m, arc(300, 313, 230, 160, 470, 6), "M 300 313 L 112 501", "M 112 371 L 112 501 L 242 501"))


@register("uni23FB", (0x23FB,))
def _(m):
    # ⏻: arco abierto arriba y asta que pasa por la abertura sin tocarlo (sin
    # unión: dos trazos separados, compatibles por construcción).
    nib = m.nib.scaled(.8)
    return drawn(m.stroke(arc(300, 286, 220, 125, 415, 6), nib) + m.stroke("M 300 330 L 300 590", nib),
                 nib_factor=.8)


@register("uni2318", (0x2318,))
def _(m):
    # ⌘: cuadrado central con cuatro lazos tangentes en las esquinas.
    nib = m.nib.scaled(.65)
    lo, hi, r = 222, 378, 86
    y0, y1 = 313 - 80, 313 + 80
    parts = [f"M {lo - r} {y0} L {hi + r} {y0}", f"M {lo - r} {y1} L {hi + r} {y1}",
             f"M {lo} {y0 - r} L {lo} {y1 + r}", f"M {hi} {y0 - r} L {hi} {y1 + r}",
             loop(lo - r, y1 + r, r, r), loop(hi + r, y1 + r, r, r),
             loop(lo - r, y0 - r, r, r), loop(hi + r, y0 - r, r, r)]
    return drawn(union(m, *parts, nib=nib), nib_factor=.65)


@register("uni2325", (0x2325,))
def _(m):
    return drawn(union(m, "M 50 540 L 214 540 L 390 90 L 550 90", "M 360 540 L 550 540"))


# ---------------------------------------------------------------------------
# Compuestos: nombre -> (códigos, componentes(m) -> Glyph)

def comma_below(base):
    def build(m):
        glyph = m.approved(base)
        x, y = glyph.anchors["bottom"]
        anchors = {k: v for k, v in glyph.anchors.items() if not k.startswith("_")}
        return Glyph(components=[(base, 0, 0), ("uni0326", x, y)], anchors=anchors, width=glyph.width)
    return build


COMPOSED = {
    "uni0218": ((0x0218,), comma_below("S")),
    "uni0219": ((0x0219,), comma_below("s")),
    "uni021A": ((0x021A,), comma_below("T")),
    "uni021B": ((0x021B,), comma_below("t")),
    "uni2015": ((0x2015,), lambda m: Glyph(components=[("emdash", 0, 0)])),
}


# ---------------------------------------------------------------------------
# Formas para mayúsculas (``case``). Los guiones, los paréntesis, los
# corchetes, las llaves y los ángulos de 0.007 ya están centrados en la altura
# de las mayúsculas (eje 313; paréntesis a 294): solo ``¡`` y ``¿``, que
# descienden por debajo de la línea base, ganan algo al subir. La forma
# ``.case`` es el glifo aprobado desplazado para apoyarse en la línea base.

def raised(base):
    def build(m):
        _, y0, _, _ = strokes.bounds(Master(400).outline(base))
        return Glyph(components=[(base, 0, -round(y0))])
    return build


CASE = {"exclamdown.case": raised("exclamdown"), "questiondown.case": raised("questiondown")}
