"""Flechas largas de la fase 10 (de 5 a 8 celdas), derivadas de las aprobadas.

Las flechas rectas y dobles de 4 celdas aprobadas en la fase 4 tienen un
tramo central sin puntos: el cuerpo es un trazo recto entre los remates. Una
flecha de N celdas se obtiene desplazando N - 4 celdas a la izquierda solo los
puntos del extremo izquierdo (x < 0). Así conserva la punta, los remates y el
grosor aprobados en cada maestro, y los tres maestros siguen siendo
compatibles para interpolar (mismo número y orden de puntos).

Las ondas (``~``) no se alargan así: su contorno tiene puntos en todo el
recorrido. Quedan pendientes de dibujo.
"""
from fontTools.pens.recordingPen import RecordingPointPen

from phase10.common import CELL

MAX_CELLS = 8
# Hueco central que debe estar libre de puntos en la flecha base.
GAP = (-1400, 200)

# (secuencia de 4 celdas aprobada, glifo base, cómo crecer la secuencia)
BASES = (
    ("--->", "op.dash.dash.dash.right.liga"),
    ("<---", "op.left.dash.dash.dash.liga"),
    ("<-->", "op.left.dash.dash.right.liga"),
    ("===>", "op.equal.equal.equal.right.liga"),
    ("<===", "op.left.equal.equal.equal.liga"),
    ("<==>", "op.left.equal.equal.right.liga"),
)
PART = {"-": "dash", "=": "equal", "~": "wave", "<": "left", ">": "right"}


def grow(sequence, extra):
    """La secuencia con ``extra`` signos de cuerpo más (el cuerpo es - o =)."""
    body = "-" if "-" in sequence else "="
    start = 1 if sequence.startswith("<") else 0
    return sequence[:start] + body * extra + sequence[start:]


def glyph_name(sequence):
    """Nombre de una ligadura nueva: el cuerpo repetido se abrevia con su número
    (``<---->`` → ``op.left.dash4.right.liga``). Los nombres deletreados de las
    largas pasaban de 31 caracteres, el límite de nombres de glifo que comprueba
    FontForge; los de 0.009 no cambian."""
    parts, index = [], 0
    while index < len(sequence):
        run = len(sequence[index:]) - len(sequence[index:].lstrip(sequence[index]))
        part = PART[sequence[index]]
        parts.append(part if run == 1 or part in ("left", "right") else f"{part}{run}")
        if part in ("left", "right"):
            run = 1
        index += run
    return "op." + ".".join(parts) + ".liga"


def long_arrows():
    """[(secuencia, glifo nuevo, glifo base, celdas añadidas)] en orden estable."""
    result = []
    for base_sequence, base in BASES:
        for extra in range(1, MAX_CELLS - len(base_sequence) + 1):
            sequence = grow(base_sequence, extra)
            result.append((sequence, glyph_name(sequence), base, extra))
    return result


def stretched_points(glyph_set, name, extra):
    """Puntos del glifo base con el extremo izquierdo desplazado ``extra`` celdas."""
    pen = RecordingPointPen()
    glyph_set.readGlyph(name, None, pen)
    contours, current = [], None
    for operator, args, kwargs in pen.value:
        if operator == "beginPath":
            current = []
        elif operator == "addPoint":
            (x, y), segment_type = args[0], args[1] if len(args) > 1 else kwargs.get("segmentType")
            if GAP[0] < x < GAP[1]:
                raise ValueError(f"{name}: punto en el tramo central ({x}, {y})")
            if x < 0:
                x -= extra * CELL
            current.append(((x, y), segment_type, kwargs.get("smooth", False)))
        elif operator == "endPath":
            contours.append(current)
        else:
            raise ValueError(f"{name}: {operator} no previsto (componentes)")
    return contours
