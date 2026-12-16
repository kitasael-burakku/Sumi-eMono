"""Glyph registry and per-master drawing context for phase 7.

Every new glyph is registered with a builder ``builder(m) -> Result`` that is
called once per master (300, 400, 700). Builders may read the approved 0.006
glyphs and earlier phase 7 results of the same master. The generator in
:mod:`phase7.extend` makes the three results compatible and writes them.
"""
from dataclasses import dataclass, field
from types import SimpleNamespace

import pathops
from fontTools.ufoLib import UFOReader

from build_font import ROOT
from phase7 import strokes

PHASE6 = ROOT / "sources/phase6"
STYLE = {300: "Light", 400: "Regular", 700: "Bold"}
ORDER = (400, 300, 700)  # Regular first: the others are aligned to it


@dataclass
class Result:
    contours: list = field(default_factory=list)
    components: list = field(default_factory=list)  # (base, dx, dy) or (base, dx, dy, (xx, xy, yx, yy))
    anchors: dict = field(default_factory=dict)
    width: int = 600
    keep_y: bool = False   # Light/Bold keep the Regular vertical extremes (letters)
    derive: float = None   # Light/Bold = Regular offset by this factor of the growth
    derive_kind: str = "text"  # "text" or "mark" growth table
    extra: list = field(default_factory=list)  # separate contours, compatible by construction (no boolean)


@dataclass
class Spec:
    name: str
    unicodes: tuple
    builder: object
    strategy: str          # compuesto, trazo, derivado, geométrico, vacío, ...
    wght: str = "variable"  # variable | invariante | sin tinta
    deps: tuple = ()
    group: str = ""
    note: str = ""


REGISTRY: dict[str, Spec] = {}


def existing_names():
    """Code point -> glyph name of the approved 0.006 repertoire."""
    reader = UFOReader(PHASE6 / "Sumi-eMono-Regular.ufo")
    glyphs = reader.getGlyphSet()
    names = {}
    for name in glyphs.keys():
        for cp in glyphs.contents and (Old(glyphs, name).unicodes):
            names[cp] = name
    return names


EXISTING = None


def existing():
    global EXISTING
    if EXISTING is None:
        EXISTING = existing_names()
    return EXISTING
ANCHOR_ADDITIONS: dict[str, object] = {}   # 0.006 glyph -> builder(m) -> {anchor: (x, y)}
UNICODE_ADDITIONS: dict[str, tuple] = {}   # 0.006 glyph -> extra code points


def register(name, unicodes=(), *, strategy, wght="variable", deps=(), group="", note=""):
    def decorator(builder):
        if name in REGISTRY:
            raise ValueError(f"duplicate glyph {name}")
        REGISTRY[name] = Spec(name, tuple(unicodes), builder, strategy, wght, tuple(deps), group, note)
        return builder
    return decorator


def add_anchors(name):
    def decorator(builder):
        ANCHOR_ADDITIONS[name] = builder
        return builder
    return decorator


class Old:
    """A 0.006 glyph read from the phase 6 UFO of one master."""

    def __init__(self, glyph_set, name):
        record = SimpleNamespace()
        pen = strokes_point_pen()
        glyph_set.readGlyph(name, record, pen)
        self.width = record.width
        self.unicodes = tuple(getattr(record, "unicodes", ()))
        self.anchors = {a["name"]: (a["x"], a["y"]) for a in getattr(record, "anchors", [])}
        self.contours = pen.contours
        self.components = pen.components


class strokes_point_pen:
    """Minimal point pen that records contours and components."""

    def __init__(self):
        self.contours, self.components, self._current = [], [], None

    def beginPath(self, identifier=None, **kwargs):
        self._current = []

    def addPoint(self, pt, segmentType=None, smooth=False, name=None, identifier=None, **kwargs):
        self._current.append((pt[0], pt[1], segmentType))

    def endPath(self):
        self.contours.append(self._current)
        self._current = None

    def addComponent(self, baseGlyphName, transformation, identifier=None, **kwargs):
        self.components.append((baseGlyphName, transformation))


class Master:
    """Drawing context of one master."""

    def __init__(self, weight, results=None):
        self.weight = weight
        self.style = STYLE[weight]
        params = strokes.MASTERS[weight]
        self.nib, self.mark = params.nib, params.mark
        self._reader = UFOReader(PHASE6 / f"Sumi-eMono-{self.style}.ufo")
        self._glyphs = self._reader.getGlyphSet()
        self._old = {}
        self.results = {} if results is None else results
        self.regular = None  # set by the generator for Light and Bold
        self.building = []

    # -- access ---------------------------------------------------------
    def is_old(self, name):
        return name in self._glyphs

    def old(self, name):
        if name not in self._old:
            self._old[name] = Old(self._glyphs, name)
        return self._old[name]

    def result(self, name):
        if name not in self.results:
            if name not in REGISTRY:
                raise KeyError(name)
            if name in self.building:
                raise RuntimeError(f"cycle: {self.building + [name]}")
            self.building.append(name)
            self.results[name] = REGISTRY[name].builder(self)
            self.building.pop()
        return self.results[name]

    def anchors(self, name):
        if self.is_old(name):
            anchors = dict(self.old(name).anchors)
            if name in ANCHOR_ADDITIONS:
                anchors.update(ANCHOR_ADDITIONS[name](self))
            return anchors
        return self.result(name).anchors

    def anchor(self, name, anchor):
        return self.anchors(name)[anchor]

    def width(self, name):
        return self.old(name).width if self.is_old(name) else self.result(name).width

    def outline(self, name, dx=0, dy=0, matrix=(1, 0, 0, 1)):
        """Decomposed point contours of a glyph, optionally transformed."""
        if self.is_old(name):
            glyph = self.old(name)
            contours = [list(c) for c in glyph.contours]
            components = [(base, t) for base, t in glyph.components]
        else:
            result = self.result(name)
            contours = [list(c) for c in result.contours]
            components = []
            for component in result.components:
                base, cx, cy, *rest = component
                xx, xy, yx, yy = rest[0] if rest else (1, 0, 0, 1)
                components.append((base, (xx, xy, yx, yy, cx, cy)))
        for base, (xx, xy, yx, yy, cx, cy) in components:
            contours += strokes.transform(self.outline(base), (xx, xy, yx, yy, cx, cy))
        a, b, c, d = matrix
        return strokes.transform(contours, (a, b, c, d, dx, dy))

    # -- drawing --------------------------------------------------------
    def stroke(self, text, nib=None):
        return strokes.stroke_path(text, nib or self.nib)

    def union(self, *parts):
        """Union of pathops paths and point-contour lists."""
        path = pathops.Path()
        for part in parts:
            if isinstance(part, pathops.Path):
                pen = path.getPen()
                part.draw(pen)
            else:
                strokes.contours_to_path(part, path)
        strokes.union(path)
        return strokes.path_contours(path)

    def difference(self, a, b):
        return strokes.path_contours(pathops.op(self._as_path(a), self._as_path(b), pathops.PathOp.DIFFERENCE,
                                                fix_winding=True, keep_starting_points=False))

    def intersection(self, a, b):
        return strokes.path_contours(pathops.op(self._as_path(a), self._as_path(b), pathops.PathOp.INTERSECTION,
                                                fix_winding=True, keep_starting_points=False))

    @staticmethod
    def _as_path(part):
        if isinstance(part, pathops.Path):
            return part
        return strokes.contours_to_path(part)

    def pick(self, light, regular, bold):
        """Per-master value (Medium/SemiBold come from interpolation)."""
        return {300: light, 400: regular, 700: bold}[self.weight]
