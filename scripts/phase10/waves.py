"""Ondas largas de la fase 10 (de 4 a 8 celdas), derivadas de las aprobadas.

Mismo criterio que :mod:`phase10.arrows`: la secuencia crece un signo de
cuerpo por celda, conserva una celda por carácter y el extremo derecho (la
punta o el remate de ``<~~``) queda fijo en su celda. Las secuencias más
largas se emiten antes en ``calt`` (precedencia) y el límite es de 8 celdas.

Una onda no tiene tramo recto: su contorno tiene puntos en todo el
recorrido. Las ondas de 3 y 4 celdas aprobadas (``~~>``, ``<~~``, ``<~~>``)
son un único contorno cuyo borde superior e inferior pasan por crestas con
tangente horizontal. Entre dos crestas consecutivas hay un periodo completo
(cresta, valle, punto medio, cresta) con la misma estructura de puntos. Para
alargar la onda:

1. se insertan ``k`` copias de ese periodo después de la segunda cresta. Cada
   copia se inclina un poco en vertical (cizalla lineal) para empezar y
   acabar a la altura de esa cresta, así que las juntas son continuas y con
   tangente horizontal;
2. el cuerpo se escala en horizontal, con el pivote en la unión con el
   extremo fijo, para que el extremo móvil (remate o punta izquierda, que se
   desplaza sin deformarse) caiga exactamente ``600 · e`` unidades más a la
   izquierda. ``k`` se elige para que la longitud de onda cambie lo menos
   posible (factor cercano a 1).

Los índices de las crestas y de los extremos se toman del Regular y se
aplican igual a Light y Bold, que tienen la misma estructura de puntos: las
ondas nuevas son compatibles para interpolar por construcción. Las puntas,
los remates y el grosor de cada maestro no cambian.
"""
from math import log

from phase10.arrows import PART, glyph_name
from phase10.common import CELL
from phase10.drawing import Glyph

MAX_CELLS = 8
PART = dict(PART, **{"~": "wave"})


# base aprobada -> (secuencia, crestas del borde superior (ua, ub), crestas del
# inferior en orden de contorno (lb, la), índices fijos, índices del extremo móvil)
BASES = {
    "op.wave.wave.right.liga": ("~~>", (5, 22), (72, 89), range(34, 61), (*range(94, 100), 0)),
    "op.left.wave.wave.liga": ("<~~", (5, 22), (52, 69), range(34, 41), (*range(74, 100), 0)),
    "op.left.wave.wave.right.liga": ("<~~>", (5, 22), (72, 89), range(34, 61), (*range(94, 120), 0)),
}


def grow(sequence, extra):
    start = 1 if sequence.startswith("<") else 0
    return sequence[:start] + "~" * extra + sequence[start:]


def wave_name(sequence):
    return glyph_name(sequence)


def long_waves():
    """[(secuencia, glifo nuevo, glifo base, celdas añadidas)] en orden estable."""
    result = []
    for base, (sequence, *_) in BASES.items():
        for extra in range(1, MAX_CELLS - len(sequence) + 1):
            longer = grow(sequence, extra)
            result.append((longer, wave_name(longer), base, extra))
    return result


def _layout(points, base, k):
    """Puntos con ``k`` periodos insertados y el papel de cada uno."""
    _, (ua, ub), (lb, la), fixed, moving = BASES[base]
    xa_u, xb_u = points[ua][0], points[ub][0]
    xa_l, xb_l = points[la][0], points[lb][0]
    period = ((xb_u - xa_u) + (xb_l - xa_l)) / 2
    fixed, moving = set(fixed), set(moving)

    def role(i):
        return "fixed" if i in fixed else "moving" if i in moving else "body"

    def copy(indices, xa, xb, ya, yb, shift):
        out = []
        for i in indices:
            x, y, kind = points[i]
            # Cizalla: la copia empieza y acaba a la altura de la cresta derecha.
            y += (yb - ya) * (xb - x) / (xb - xa)
            out.append((x + shift, y, kind, "body"))
        return out

    upper_left = [(x - k * period, y, t, role(i)) for i, (x, y, t) in enumerate(points[:ub + 1])]
    upper_copies = []
    for c in range(k - 1, -1, -1):
        upper_copies += copy(range(ua + 1, ub + 1), xa_u, xb_u, points[ua][1], points[ub][1], -c * period)
    middle = [(x, y, t, role(i)) for i, (x, y, t) in enumerate(points) if ub < i <= lb]
    lower_copies = []
    for c in range(k):
        lower_copies += copy(range(lb + 1, la + 1), xa_l, xb_l, points[la][1], points[lb][1], -c * period)
    lower_left = [(x - k * period, y, t, role(i)) for i, (x, y, t) in enumerate(points) if i > lb]
    return upper_left + upper_copies + middle + lower_copies + lower_left, period


def _choose_k(points, base, extra):
    _, (ua, ub), _, fixed, moving = BASES[base]
    period = points[ub][0] - points[ua][0]
    pivot = points[min(fixed)][0]
    end = points[0][0]
    span = pivot - end
    best = min(range(0, 8), key=lambda k: abs(log((span + extra * CELL) / (span + k * period))))
    return best


def stretched_wave(master, base, extra, k=None):
    """El glifo base de ``master`` alargado ``extra`` celdas."""
    glyph = master.approved(base)
    if len(glyph.contours) != 1 or glyph.components:
        raise ValueError(f"{base}: se esperaba un único contorno")
    points = glyph.contours[0]
    if k is None:
        k = _choose_k(points, base, extra)
    laid, _ = _layout(points, base, k)
    _, _, _, fixed, moving = BASES[base]
    pivot = points[min(fixed)][0]
    end_before = points[0][0]               # unión del extremo móvil (índice 0)
    end_inserted = next(x for x, y, t, r in laid if r == "moving")  # índice 0 tras insertar
    target = end_before - extra * CELL
    scale = (pivot - target) / (pivot - end_inserted)
    moved = []
    for x, y, kind, role in laid:
        if role == "body":
            x = pivot + (x - pivot) * scale
        elif role == "moving":
            x = x + (pivot + (end_inserted - pivot) * scale) - end_inserted
        moved.append((round(x), round(y), kind))
    return Glyph(contours=[moved], width=glyph.width), k, scale
