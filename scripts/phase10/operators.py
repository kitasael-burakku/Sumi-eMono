"""Ligaduras redibujadas en la fase 10: ``<=>`` y la familia de tuberías.

Hasta 0.009 ``<=>`` se dibujaba como la flecha doble ⟺ y ``|>`` como ↦.
La autora pidió redibujarlas conservando la identidad de cada operador:

* ``<=>`` (comparación de tres vías, «nave espacial») son los tres signos
  aprobados ``<``, ``=`` y ``>`` sin cambiar su dibujo, agrupados: los
  ángulos se acercan al igual y dejan un hueco fijo, así que se lee como un
  solo operador de comparación y no como una flecha (``<==>`` sigue siendo
  la flecha doble).
* ``|>`` (tubería) es la barra y el ``>`` aprobado formando un triángulo
  abierto ▷: la barra tiene la altura de los brazos del ``>`` y queda junto a
  sus extremos con un hueco mínimo. El conjunto se centra en sus dos celdas.
  ``<|`` es su simétrico, y ``||>`` y ``<||`` añaden una segunda barra, para
  que la familia sea coherente (``|->`` y ``<-|`` siguen siendo ↦ y ↤).

Todo son contornos aprobados desplazados más barras trazadas con la plumilla
de cada maestro: sin uniones, misma estructura en los tres maestros.
"""
from phase7 import strokes
from phase10.drawing import Glyph

# Hueco entre cada ángulo y el igual de <=> (unidades, por maestro).
SPACESHIP_GAP = {300: 90, 400: 80, 700: 60}
# Hueco entre la barra y los extremos de los brazos del ángulo.
PIPE_GAP = {300: 28, 400: 30, 700: 24}
# Hueco entre las dos barras de ||> y <||.
BARS_GAP = {300: 70, 400: 70, 700: 60}

REDRAWN = {
    "<=>": "op.left.equal.right.liga",
    "|>": "op.bar.right.liga",
    "<|": "op.left.bar.liga",
    "||>": "op.bar.bar.right.liga",
    "<||": "op.left.bar.bar.liga",
}


def spaceship(m):
    less, equal, greater = (m.outline(n) for n in ("less", "equal", "greater"))
    gap = SPACESHIP_GAP[m.weight]
    _, _, less_right, _ = strokes.bounds(less)
    equal_left, _, equal_right, _ = strokes.bounds(equal)
    greater_left, _, _, _ = strokes.bounds(greater)
    # Celdas: < en -1200, = en -600, > en 0 (la ligadura acaba en la última celda).
    less_shift = (equal_left - 600) - gap - (less_right - 1200)
    greater_shift = (equal_right - 600) + gap - greater_left
    contours = (strokes.transform(less, (1, 0, 0, 1, -1200 + less_shift, 0))
                + strokes.transform(equal, (1, 0, 0, 1, -600, 0))
                + strokes.transform(greater, (1, 0, 0, 1, greater_shift, 0)))
    return Glyph(contours=strokes.rounded(contours))


def _pipe(m, bars, pointing_right, cells):
    angle = m.outline("greater" if pointing_right else "less")
    x0, y0, x1, y1 = strokes.bounds(angle)
    hx, hy = m.nib
    gap, between = PIPE_GAP[m.weight], BARS_GAP[m.weight]
    # Anchura total: barras + huecos + ángulo; centrada en sus celdas.
    width = bars * 2 * hx + (bars - 1) * between + gap + (x1 - x0)
    centre = -600 * (cells - 1) / 2 + 300
    left = centre - width / 2
    contours = []
    if pointing_right:
        x = left + hx
        for _ in range(bars):
            contours += m.stroke(f"M {x:.2f} {y0 + hy:.2f} L {x:.2f} {y1 - hy:.2f}")
            x += 2 * hx + between
        angle_left = left + bars * 2 * hx + (bars - 1) * between + gap
        contours += strokes.transform(angle, (1, 0, 0, 1, angle_left - x0, 0))
    else:
        contours += strokes.transform(angle, (1, 0, 0, 1, left - x0, 0))
        x = left + (x1 - x0) + gap + hx
        for _ in range(bars):
            contours += m.stroke(f"M {x:.2f} {y0 + hy:.2f} L {x:.2f} {y1 - hy:.2f}")
            x += 2 * hx + between
    return Glyph(contours=strokes.rounded(contours))


BUILDERS = {
    "op.left.equal.right.liga": spaceship,
    "op.bar.right.liga": lambda m: _pipe(m, 1, True, 2),
    "op.left.bar.liga": lambda m: _pipe(m, 1, False, 2),
    "op.bar.bar.right.liga": lambda m: _pipe(m, 2, True, 3),
    "op.left.bar.bar.liga": lambda m: _pipe(m, 2, False, 3),
}
