"""Contexto de dibujo de la fase 10: lee los maestros de 0.007 y escribe glifos.

Cada glifo nuevo o redibujado de la fase 10 es una función ``builder(m)`` que
se llama una vez por maestro (300, 400, 700) y devuelve un :class:`Glyph`. Los
glifos aprobados se leen siempre de ``sources/phase7`` (0.007, que nunca se
modifica), con sus componentes descompuestos cuando hace falta.

Las construcciones de esta fase evitan las operaciones booleanas siempre que
pueden: desplazar, copiar o trazar el mismo esqueleto con la plumilla de cada
maestro da la misma estructura de puntos en los tres, y por tanto una variable
interpolable sin armonizar. Cuando un dibujo necesita una unión (``∅``), se
recurre al armonizador de la fase 7.
"""
from dataclasses import dataclass, field
from functools import lru_cache
from types import SimpleNamespace

from fontTools.ufoLib import UFOReader

from phase7 import strokes
from phase10.common import MASTERS, PHASE7_SOURCE, ufo

# Plumillas calibradas de la fase 7 (Light, Regular, Bold).
NIBS = {weight: strokes.MASTERS[weight].nib for weight in MASTERS}


@dataclass
class Glyph:
    """Resultado de un builder en un maestro.

    ``contours`` son listas de ``(x, y, tipo)`` (tipo ``None`` para los puntos
    fuera de curva, como en la fase 7). ``components`` son ``(base, dx, dy)``.
    """
    contours: list = field(default_factory=list)
    components: list = field(default_factory=list)
    anchors: dict = field(default_factory=dict)
    width: int = 600
    unicodes: tuple = ()


@lru_cache(maxsize=None)
def _glyph_set(weight):
    return UFOReader(ufo(weight, PHASE7_SOURCE)).getGlyphSet()


class _Pen:
    def __init__(self):
        self.contours, self.components, self._current = [], [], None

    def beginPath(self, identifier=None, **kwargs):
        self._current = []

    def addPoint(self, pt, segmentType=None, smooth=False, name=None, identifier=None, **kwargs):
        self._current.append((pt[0], pt[1], segmentType))

    def endPath(self):
        self.contours.append(self._current)

    def addComponent(self, base, transformation, identifier=None, **kwargs):
        self.components.append((base, tuple(transformation)))


@lru_cache(maxsize=None)
def approved(weight, name):
    """Glifo de 0.007: (avance, códigos, anclas, contornos, componentes)."""
    record, pen = SimpleNamespace(), _Pen()
    _glyph_set(weight).readGlyph(name, record, pen)
    anchors = {a["name"]: (a["x"], a["y"]) for a in getattr(record, "anchors", None) or []}
    return SimpleNamespace(width=record.width, unicodes=tuple(getattr(record, "unicodes", ()) or ()),
                           anchors=anchors, contours=pen.contours, components=pen.components)


class Master:
    def __init__(self, weight):
        self.weight = weight
        self.style = MASTERS[weight]
        self.nib = NIBS[weight]

    def approved(self, name):
        return approved(self.weight, name)

    def outline(self, name, dx=0, dy=0, matrix=(1, 0, 0, 1)):
        """Contornos descompuestos de un glifo de 0.007, desplazados."""
        glyph = self.approved(name)
        contours = [list(c) for c in glyph.contours]
        for base, (xx, xy, yx, yy, cx, cy) in glyph.components:
            contours += strokes.transform(self.outline(base), (xx, xy, yx, yy, cx, cy))
        a, b, c, d = matrix
        return strokes.transform(contours, (a, b, c, d, dx, dy))

    def stroke(self, text, nib=None):
        """Contornos de un esqueleto trazado con la plumilla (sin unión)."""
        path = strokes.stroke_path(text, nib or self.nib)
        return strokes.path_contours(path)

    def union(self, *parts):
        import pathops
        path = pathops.Path()
        for part in parts:
            strokes.contours_to_path(part, path)
        strokes.union(path)
        return strokes.path_contours(path)

    def pick(self, light, regular, bold):
        return {300: light, 400: regular, 700: bold}[self.weight]


def signature(glyph):
    """Estructura de puntos (para comprobar la compatibilidad entre maestros)."""
    return ([[kind is not None for _, _, kind in c] for c in glyph.contours],
            [c[0] for c in glyph.components], sorted(glyph.anchors))


def bounds(contours):
    return strokes.bounds(contours)


def make_compatible(name, results, wght="variable", fit=True):
    """Da a Light y Bold la estructura de puntos del Regular (fase 7).

    ``results`` es ``{peso: phase7.context.Result}`` con el dibujo propio de
    cada maestro (uniones incluidas). Se usa el mismo procedimiento que en la
    fase 7: alinear, armonizar o, si nada encaja, derivar del Regular con el
    crecimiento calibrado. Devuelve ``(método, {peso: Glyph})``.
    """
    from phase7.context import Spec
    from phase7.extend import compatible_outlines, fit_cell

    spec = Spec(name, (), None, "fase 10", wght)
    shim = {weight: SimpleNamespace(results={name: result}) for weight, result in results.items()}
    method = compatible_outlines(name, spec, shim)
    if fit:
        fit_cell(name, spec, shim)
    weights = (400, 300, 700)
    pruned = strokes.prune([results[w].contours for w in weights])
    out = {}
    for weight, contours in zip(weights, pruned):
        result = results[weight]
        out[weight] = Glyph(contours=strokes.rounded(strokes.spread(contours)), anchors=dict(result.anchors),
                            width=result.width)
    return method, out
