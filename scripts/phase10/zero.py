"""Cero de la fase 10: Z1 (diagonal dentro del óvalo) y Z2 (cero con punto).

La autora aprobó Z1 como cero principal **conservando el contorno manuscrito**
del cero aprobado: solo cambia la diagonal. El cero de 0.007 es un único
dibujo en el que la diagonal atraviesa el óvalo y sobresale por abajo a la
izquierda y por arriba a la derecha (tres contornos: el exterior con las dos
puntas y el contraforma partido en dos mitades). La cirugía es puntual:

* **Exterior.** Se quitan las dos puntas: los puntos entre las esquinas de
  unión de cada punta (índices 0–12 abajo y 24–34 arriba en los tres
  maestros). Los puntos fuera de curva que quedan a cada lado son los del
  trazo manuscrito original, así que el óvalo se cierra con sus propias
  tangentes y no con una elipse geométrica.
* **Contraforma.** Las dos mitades se unen en una sola, quitando el lado
  recto de cada una (el borde de la diagonal) y las esquinas; las curvas
  manuscritas de cada mitad se encadenan por sus puntos fuera de curva.
* **Diagonal Z1.** Un trazo recto con la plumilla de cada maestro, en la
  dirección de la diagonal original y por el centro de la antigua banda,
  alargado hasta dejar una holgura fija con el contraforma en los dos
  extremos. Ajuste óptico: la diagonal es algo más fina que el óvalo (más en
  Bold, donde el contraforma es estrecho), para que el cero no se cierre a
  tamaños de terminal.
* **Punto Z2.** Una cápsula corta en el centro de la antigua banda, con la
  misma holgura mínima.

Los índices son los mismos en los tres maestros (estructura compatible), así
que el resultado interpola sin armonizar.
"""
from math import hypot

from phase7 import strokes
from phase10.drawing import Glyph

# Puntos que se quitan del contorno exterior (las dos puntas de la diagonal).
OUTER_DROP = set(range(0, 13)) | set(range(24, 35))
# Contraforma unido: tramos manuscritos que se conservan, en orden, y entre
# ellos un puente suave (dos puntos fuera de curva) con las tangentes de los
# extremos: arriba a la izquierda (mitad 1, 0 → 6) y abajo a la derecha
# (mitad 2, 6 → 12).
COUNTER_RUNS = ((1, 0, 6), (2, 6, 12))
# Lados rectos (borde de la diagonal) de cada mitad: dirección de la diagonal.
DIAGONAL_EDGES = ((1, 9, 13), (2, 4, 0))

# Ajustes ópticos por maestro (Light, Regular, Bold).
STROKE_SCALE = {300: 0.92, 400: 0.88, 700: 0.74}   # grosor de la diagonal / plumilla
CLEARANCE = {300: 46, 400: 44, 700: 36}            # holgura con el contraforma (u)
# Ajuste óptico del contraforma de Bold: el punto manuscrito 6 de la mitad
# izquierda (y su control 5) hacía una muesca que la diagonal tapaba en 0.007.
NUDGE = {700: {(1, 5): (4, 0), (1, 6): (10, 0)}}
DOT = {300: (1.30, 14), 400: (1.22, 14), 700: (0.92, 8)}  # (plumilla, semilargo)


def _ring(glyph, weight):
    outer, half_a, half_b = glyph.contours
    halves = {1: list(half_a), 2: list(half_b)}
    for (c, i), (dx, dy) in NUDGE.get(weight, {}).items():
        x, y, kind = halves[c][i]
        halves[c][i] = (x + dx, y + dy, kind)
    ring_outer = [p for i, p in enumerate(outer) if i not in OUTER_DROP]
    counter = []
    runs = [halves[c][a:b + 1] for c, a, b in COUNTER_RUNS]
    for k, run in enumerate(runs):
        following = runs[(k + 1) % len(runs)]
        counter += run
        counter += _bridge(run[-2], run[-1], following[0], following[1])
    start = next(i for i, p in enumerate(ring_outer) if p[2])
    return [ring_outer[start:] + ring_outer[:start], counter]


def _bridge(before, start, end, after):
    """Dos puntos fuera de curva entre ``start`` y ``end`` con sus tangentes."""
    p0, p1 = complex(*start[:2]), complex(*end[:2])
    t0 = p0 - complex(*before[:2])
    t1 = complex(*after[:2]) - p1
    t0, t1 = t0 / abs(t0), t1 / abs(t1)
    # Intersección de las tangentes: el asa es 0,552 de cada distancia (arco).
    det = (t0.conjugate() * t1).imag
    h0 = h1 = 0.4 * abs(p1 - p0)
    if abs(det) > 1e-6:
        a = ((p1 - p0).conjugate() * t1).imag / det
        b = ((p1 - p0).conjugate() * t0).imag / det
        if a > 0 and b > 0:
            h0, h1 = 0.552 * a, 0.552 * b
    c0, c1, c2, c3 = p0, p0 + h0 * t0, p1 - h1 * t1, p1
    # Cúbica partida por la mitad; cada mitad, una cuadrática (control de la
    # aproximación de un solo segmento). El punto implícito entre los dos
    # controles queda en la mitad de la cúbica.
    m01, m12, m23 = (c0 + c1) / 2, (c1 + c2) / 2, (c2 + c3) / 2
    a, b = (m01 + m12) / 2, (m12 + m23) / 2
    mid = (a + b) / 2
    first = (3 * (m01 + a) - (c0 + mid)) / 4
    second = (3 * (b + m23) - (mid + c3)) / 4
    return [(first.real, first.imag, None), (second.real, second.imag, None)]


def _axis(glyph):
    """Centro y dirección unitaria de la banda de la diagonal original."""
    contours = glyph.contours
    ends = [contours[c][i] for c, a, b in DIAGONAL_EDGES for i in (a, b)]
    cx = sum(p[0] for p in ends) / 4
    cy = sum(p[1] for p in ends) / 4
    dx = dy = 0.0
    for c, a, b in DIAGONAL_EDGES:
        (x0, y0, _), (x1, y1, _) = contours[c][a], contours[c][b]
        if y1 < y0:
            x0, y0, x1, y1 = x1, y1, x0, y0
        length = hypot(x1 - x0, y1 - y0)
        dx += (x1 - x0) / length
        dy += (y1 - y0) / length
    length = hypot(dx, dy)
    return (cx, cy), (dx / length, dy / length)


def _flatten(contour, steps=12):
    """Polígono de un contorno cuadrático (para medir distancias)."""
    start = next(i for i, p in enumerate(contour) if p[2])
    points = contour[start:] + contour[:start]
    out = [points[0][:2]]
    pending = []
    for x, y, kind in points[1:] + points[:1]:
        if kind is None:
            pending.append((x, y))
            continue
        if not pending:
            out.append((x, y))
            continue
        ctrl = pending
        on = [out[-1]]
        for a, b in zip(ctrl, ctrl[1:]):
            on.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
        on.append((x, y))
        for k, c in enumerate(ctrl):
            p0, p2 = on[k], on[k + 1]
            for s in range(1, steps + 1):
                t = s / steps
                out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p2[0],
                            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p2[1]))
        pending = []
    return out


def _segment_distance(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    vx, vy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy or 1)))
    return hypot(px - ax - t * vx, py - ay - t * vy)


def gap(contours, polygon):
    """Distancia mínima entre unos contornos y un polígono cerrado."""
    best = float("inf")
    edges = list(zip(polygon, polygon[1:] + polygon[:1]))
    for contour in contours:
        for p in _flatten(contour, 6):
            for a, b in edges:
                best = min(best, _segment_distance(p, a, b))
    return best


def _diagonal(m, counter, centre, direction, nib):
    cx, cy = centre
    dx, dy = direction
    polygon = _flatten(counter)
    clearance = CLEARANCE[m.weight]

    def stroke(t0, t1):
        return m.stroke(f"M {cx - t0 * dx:.2f} {cy - t0 * dy:.2f} L {cx + t1 * dx:.2f} {cy + t1 * dy:.2f}", nib)

    lengths = [40.0, 40.0]
    for end in (0, 1):
        low, high = 1.0, 400.0
        for _ in range(30):
            middle = (low + high) / 2
            trial = list(lengths)
            trial[end] = middle
            if gap(stroke(*trial), polygon) >= clearance:
                low = middle
            else:
                high = middle
        lengths[end] = low
    return stroke(*lengths), lengths


def zero_z1(m):
    glyph = m.approved("zero")
    ring = _ring(glyph, m.weight)
    centre, direction = _axis(glyph)
    nib = m.nib.scaled(STROKE_SCALE[m.weight])
    diagonal, _ = _diagonal(m, ring[1], centre, direction, nib)
    return Glyph(contours=strokes.rounded(ring + diagonal), anchors=dict(glyph.anchors),
                 width=glyph.width, unicodes=glyph.unicodes)


def zero_z2(m):
    glyph = m.approved("zero")
    ring = _ring(glyph, m.weight)
    (cx, cy), _ = _axis(glyph)
    scale, half = DOT[m.weight]
    dot = m.stroke(f"M {cx:.2f} {cy - half:.2f} L {cx:.2f} {cy + half:.2f}", m.nib.scaled(scale))
    return Glyph(contours=strokes.rounded(ring + dot), anchors=dict(glyph.anchors), width=glyph.width)


def measures(m):
    """Holguras reales (para el informe): diagonal y punto frente al contraforma."""
    z1, z2 = zero_z1(m), zero_z2(m)
    counter = _flatten(z1.contours[1])
    return {"diagonal": round(gap(z1.contours[2:], counter), 1), "punto": round(gap(z2.contours[2:], counter), 1)}
