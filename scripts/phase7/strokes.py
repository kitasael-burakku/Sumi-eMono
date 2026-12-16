"""Stroke toolkit for the phase 7 drawings.

A drawing is a centreline skeleton written in a small SVG-like path language
and expanded with an elliptical nib calibrated on each 0.006 master. Every
smooth run becomes one closed "sausage" with round caps; corners become round
joins when the runs are unioned with skia-pathops. The same skeleton is used
for the three masters, and :func:`align` makes the unions point-compatible or
raises, so an interpolation problem is never hidden.

Contours use the TrueType convention of the 0.006 UFOs: outer contours run
clockwise and counters counter-clockwise. A contour is a list of
``(x, y, segment_type)`` tuples where ``segment_type`` is ``"line"``,
``"qcurve"`` or ``None`` for an off-curve point.
"""
from cmath import exp, phase
import math
from math import pi, sqrt
import re
from typing import NamedTuple

import pathops
from fontTools.pens.recordingPen import RecordingPen


class Nib(NamedTuple):
    hx: float  # half thickness of a vertical stroke
    hy: float  # half thickness of a horizontal stroke

    def scaled(self, factor):
        return Nib(self.hx * factor, self.hy * factor)


class Master(NamedTuple):
    weight: int
    nib: Nib
    mark: Nib


# Calibrated on build/phase6/direct (see docs/FASE-7-PROGRESO.md).
MASTERS = {
    300: Master(300, Nib(31.5, 28.5), Nib(26.5, 26.5)),
    400: Master(400, Nib(42.5, 37.0), Nib(30.0, 30.0)),
    700: Master(700, Nib(65.0, 53.0), Nib(34.5, 34.0)),
}

TOKEN = re.compile(r"[MLQCZmlqcz]|-?\d+(?:\.\d+)?")


def parse(text):
    """Parse ``M x y L x y Q cx cy x y C ... Z`` into subpaths of segments."""
    tokens = TOKEN.findall(text)
    subpaths, segments, current, start, command = [], [], None, None, None
    closed = False
    i = 0

    def number():
        nonlocal i
        value = float(tokens[i])
        i += 1
        return value

    def point():
        return complex(number(), number())

    while i < len(tokens):
        token = tokens[i]
        if token.isalpha():
            command = token.upper()
            i += 1
        if command == "M":
            if segments:
                subpaths.append((segments, closed))
            segments, closed = [], False
            current = start = point()
            command = "L"
        elif command == "L":
            end = point()
            segments.append((current, end))
            current = end
        elif command == "Q":
            control, end = point(), point()
            segments.append((current, control, end))
            current = end
        elif command == "C":
            c1, c2, end = point(), point(), point()
            segments.append((current, c1, c2, end))
            current = end
        elif command == "Z":
            if abs(current - start) > 1e-6:
                segments.append((current, start))
            closed = True
            current = start
            command = None
    if segments:
        subpaths.append((segments, closed))
    return subpaths


def evaluate(segment, t):
    if len(segment) == 2:
        a, b = segment
        return a + (b - a) * t
    if len(segment) == 3:
        a, b, c = segment
        return (1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c
    a, b, c, d = segment
    s = 1 - t
    return s ** 3 * a + 3 * s * s * t * b + 3 * s * t * t * c + t ** 3 * d


def derivative(segment, t):
    if len(segment) == 2:
        return segment[1] - segment[0]
    if len(segment) == 3:
        a, b, c = segment
        return 2 * (1 - t) * (b - a) + 2 * t * (c - b)
    a, b, c, d = segment
    s = 1 - t
    return 3 * s * s * (b - a) + 6 * s * t * (c - b) + 3 * t * t * (d - c)


def tangent(segment, t):
    d = derivative(segment, t)
    if abs(d) < 1e-9:  # degenerate handle: look a little inside the segment
        d = evaluate(segment, min(1, t + 1e-3)) - evaluate(segment, max(0, t - 1e-3))
    return d / abs(d)


def support(normal, nib):
    """Point of the nib ellipse whose outward normal is ``normal``."""
    a, b = nib.hx, nib.hy
    x, y = normal.real, normal.imag
    d = sqrt((a * x) ** 2 + (b * y) ** 2)
    return complex(a * a * x / d, b * b * y / d)


def intersect(p, u, q, v):
    """Intersection of the lines p + s u and q + t v, or None if parallel."""
    det = u.real * v.imag - u.imag * v.real
    if abs(det) < 1e-9:
        return None
    w = q - p
    s = (w.real * v.imag - w.imag * v.real) / det
    return p + u * s


def quad_between(p, tp, q, tq):
    """Quadratic piece from p to q with the given end tangents."""
    control = intersect(p, tp, q, tq)
    if control is None:
        return [("L", q)]
    # Reject controls that shoot far away (near-parallel tangents).
    chord = abs(q - p)
    if abs(control - p) > 2 * chord or abs(control - q) > 2 * chord:
        return [("L", q)]
    return [("Q", control, q)]


def pieces(segment, max_turn=pi / 7):
    """Split a skeleton segment into pieces with a small turning angle."""
    if len(segment) == 2:
        return [(0.0, 1.0)]
    samples = 24
    turn, previous = 0.0, tangent(segment, 0)
    for k in range(1, samples + 1):
        current = tangent(segment, k / samples)
        turn += abs(phase(current / previous))
        previous = current
    count = max(1, min(8, int(turn / max_turn + 0.999)))
    return [(k / count, (k + 1) / count) for k in range(count)]


def runs(segments, closed, corner=0.14):
    """Group consecutive segments into smooth runs split at corners."""
    groups = [[segments[0]]]
    for previous, segment in zip(segments, segments[1:]):
        if abs(phase(tangent(segment, 0) / tangent(previous, 1))) > corner:
            groups.append([segment])
        else:
            groups[-1].append(segment)
    smooth_loop = closed and abs(phase(tangent(segments[0], 0) / tangent(segments[-1], 1))) <= corner
    if closed and smooth_loop and len(groups) > 1:
        groups[0] = groups.pop() + groups[0]
    return groups, closed and smooth_loop and len(groups) == 1


def side(run, nib, sign):
    """Offset of a run on one side (sign=1 left, -1 right), as path ops."""
    ops, first = [], None
    for segment in run:
        for t0, t1 in pieces(segment):
            p0, p1 = evaluate(segment, t0), evaluate(segment, t1)
            d0, d1 = tangent(segment, t0), tangent(segment, t1)
            q0 = p0 + support(d0 * 1j * sign, nib)
            q1 = p1 + support(d1 * 1j * sign, nib)
            if first is None:
                first = q0
            if len(segment) == 2:
                ops.append(("L", q1))
            else:
                ops.extend(quad_between(q0, d0, q1, d1))
    return first, ops


def cap(centre, direction, nib, steps=4):
    """Half ellipse around ``centre`` from the left normal to the right one,
    passing through ``direction``."""
    ops = []
    start = direction * 1j
    previous_normal = start
    previous_point = centre + support(start, nib)
    for k in range(1, steps + 1):
        normal = start * exp(-1j * pi * k / steps)
        point = centre + support(normal, nib)
        # Tangent of the ellipse is perpendicular to its normal.
        ops.extend(quad_between(previous_point, previous_normal * -1j, point, normal * -1j))
        previous_normal, previous_point = normal, point
    return ops


def reverse_ops(first, ops):
    """Reverse a list of path ops that starts at ``first``."""
    points = [first] + [op[-1] for op in ops]
    out = []
    for index in range(len(ops) - 1, -1, -1):
        op = ops[index]
        target = points[index]
        if op[0] == "L":
            out.append(("L", target))
        else:
            out.append(("Q", op[1], target))
    return points[-1], out


def sausage(run, nib):
    """Closed outline of an open smooth run with round caps (clockwise)."""
    left_start, left = side(run, nib, 1)
    right_start, right = side(run, nib, -1)
    end = run[-1][-1]
    end_dir = tangent(run[-1], 1)
    start = run[0][0]
    start_dir = tangent(run[0], 0)
    contour = [("M", left_start), *left]
    contour.extend(cap(end, end_dir, nib))
    right_end, right_back = reverse_ops(right_start, right)
    contour.extend(right_back)
    contour.extend(cap(start, -start_dir, nib))
    return [contour]


def ring(run, nib):
    """Outer and inner outlines of a closed smooth run."""
    left_start, left = side(run, nib, 1)
    right_start, right = side(run, nib, -1)
    right_end, right_back = reverse_ops(right_start, right)
    return [[("M", left_start), *left], [("M", right_end), *right_back]]


def to_path(contours, path=None):
    path = pathops.Path() if path is None else path
    pen = path.getPen()
    for contour in contours:
        for op in contour:
            if op[0] == "M":
                pen.moveTo(_xy(op[1]))
            elif op[0] == "L":
                pen.lineTo(_xy(op[1]))
            else:
                pen.qCurveTo(_xy(op[1]), _xy(op[2]))
        pen.closePath()
    return path


def _xy(point):
    return (point.real, point.imag)


def stroke_path(text, nib, path=None):
    """Add the stroked skeleton ``text`` to a pathops path."""
    path = pathops.Path() if path is None else path
    for segments, closed in parse(text):
        groups, loop = runs(segments, closed)
        if loop:
            to_path(ring(groups[0], nib), path)
        else:
            for run in groups:
                to_path(sausage(run, nib), path)
    return path


def fill_path(text, path=None):
    """Add closed skeleton shapes filled (no stroke) to a pathops path."""
    path = pathops.Path() if path is None else path
    pen = path.getPen()
    for segments, _ in parse(text):
        pen.moveTo(_xy(segments[0][0]))
        for segment in segments:
            if len(segment) == 2:
                pen.lineTo(_xy(segment[1]))
            elif len(segment) == 3:
                pen.qCurveTo(_xy(segment[1]), _xy(segment[2]))
            else:
                from fontTools.cu2qu import curve_to_quadratic
                spline = curve_to_quadratic([_xy(p) for p in segment], 0.5)
                pen.qCurveTo(*spline[1:])
        pen.closePath()
    return path


def contours_to_path(contours, path=None):
    """Add point contours (``(x, y, type)``) to a pathops path."""
    path = pathops.Path() if path is None else path
    pen = path.getPen()
    for contour in contours:
        _draw_points(contour, pen)
    return path


def _draw_points(contour, pen):
    # Rotate so the contour starts at an on-curve point.
    start = next(i for i, p in enumerate(contour) if p[2])
    points = contour[start:] + contour[:start]
    pen.moveTo(points[0][:2])
    pending = []
    for x, y, kind in points[1:] + points[:1]:
        if kind is None:
            pending.append((x, y))
        elif kind == "line" and not pending:
            pen.lineTo((x, y))
        else:
            pen.qCurveTo(*pending, (x, y))
            pending = []
    pen.closePath()


def path_contours(path):
    """Read pathops output as clockwise-outer TrueType point contours."""
    recording = RecordingPen()
    path.draw(recording)
    contours, current = [], None
    for command, args in recording.value:
        if command == "moveTo":
            current = [(*args[0], "line")]
        elif command == "lineTo":
            current.append((*args[0], "line"))
        elif command == "qCurveTo" and args[-1] is None:
            # Contour made only of off-curve points: make the implied points explicit.
            offs = list(args[:-1])
            current = []
            for i, (x, y) in enumerate(offs):
                nx, ny = offs[(i + 1) % len(offs)]
                current.append((x, y, None))
                current.append(((x + nx) / 2, (y + ny) / 2, "qcurve"))
            contours.append(current)
            current = None
        elif command == "qCurveTo":
            *controls, end = args
            current.extend((x, y, None) for x, y in controls)
            current.append((*end, "qcurve"))
        elif command == "curveTo":
            raise ValueError("cubic output is not expected")
        elif command in ("closePath", "endPath"):
            if current is None:
                continue
            # pathops repeats the start point when the contour closes with a curve.
            if len(current) > 1 and current[-1][:2] == current[0][:2]:
                kind = current[-1][2]
                current.pop()
                current[0] = (*current[0][:2], kind)
            contours.append(current)
            current = None
    # pathops can leave zero-area slivers where two edges coincide.
    contours = [c for c in contours if abs(signed_area(c)) >= 1]
    return orient(contours)


def signed_area(contour):
    pts = [complex(x, y) for x, y, _ in contour]
    return sum((a.real * b.imag - a.imag * b.real) for a, b in zip(pts, pts[1:] + pts[:1])) / 2


def _inside(point, contour):
    x, y = point
    pts = [(px, py) for px, py, _ in contour]
    inside = False
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if (y0 > y) != (y1 > y):
            cross = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
            if cross > x:
                inside = not inside
    return inside


def orient(contours):
    """Outer contours clockwise, counters counter-clockwise (by nesting depth)."""
    result = []
    for index, contour in enumerate(contours):
        probe = contour[0][:2]
        depth = sum(1 for j, other in enumerate(contours) if j != index and _inside(probe, other))
        want_clockwise = depth % 2 == 0
        clockwise = signed_area(contour) < 0
        if want_clockwise != clockwise:
            contour = reverse_contour(contour)
        result.append(contour)
    return result


def reverse_contour(contour):
    """Reverse a point contour; each on-curve type names the arriving segment."""
    first = next(i for i, p in enumerate(contour) if p[2])
    points = contour[first:] + contour[:first]
    ons = [i for i, p in enumerate(points) if p[2]]
    out = []
    for k in range(len(ons) - 1, -1, -1):
        end, start = ons[k], ons[k - 1]
        controls = points[start + 1:end] if start < end else points[start + 1:] + points[:end]
        kind = points[end][2]
        out.extend((x, y, None) for x, y, _ in reversed(controls))
        out.append((points[start][0], points[start][1], kind))
    return out


def union(path):
    path.simplify(fix_winding=True, keep_starting_points=False)
    return path


def transform(contours, matrix=(1, 0, 0, 1, 0, 0)):
    a, b, c, d, e, f = matrix
    out = [[(a * x + c * y + e, b * x + d * y + f, k) for x, y, k in contour] for contour in contours]
    if a * d - b * c < 0:
        out = [reverse_contour(contour) for contour in out]
    return out


def bounds(contours):
    xs = [x for c in contours for x, _, _ in c]
    ys = [y for c in contours for _, y, _ in c]
    return min(xs), min(ys), max(xs), max(ys)


def remap_y(contours, low, high, target_low, target_high):
    scale = (target_high - target_low) / (high - low)
    return [[(x, target_low + (y - low) * scale, k) for x, y, k in contour] for contour in contours]


def rounded(contours):
    return [[(round(x), round(y), k) for x, y, k in contour] for contour in contours]


def signature(contours):
    return tuple(tuple(k for _, _, k in contour) for contour in contours)


def _rotations(contour):
    for shift in range(len(contour)):
        if contour[shift][2]:
            yield shift, contour[shift:] + contour[:shift]


def align(reference, other):
    """Reorder and rotate ``other`` so it matches ``reference`` point by point.

    Raises ValueError if the contours are not structurally compatible.
    """
    if len(reference) != len(other):
        raise ValueError(f"contour count {len(reference)} != {len(other)}")
    remaining = list(other)
    result = []
    for contour in reference:
        rx, ry = _centre(contour)
        candidates = [c for c in remaining if len(c) == len(contour)]
        best = None
        for candidate in candidates:
            for _, rotated in _rotations(candidate):
                if tuple(k for *_, k in rotated) != tuple(k for *_, k in contour):
                    continue
                cost = sum((x - a) ** 2 + (y - b) ** 2 for (x, y, _), (a, b, _) in zip(rotated, contour))
                if best is None or cost < best[0]:
                    best = (cost, candidate, rotated)
        if best is None:
            raise ValueError(f"no compatible contour for {len(contour)} points near ({rx:.0f}, {ry:.0f})")
        remaining.remove(best[1])
        result.append(best[2])
    return result


def _centre(contour):
    xs = [x for x, _, _ in contour]
    ys = [y for _, y, _ in contour]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def canonical(contours):
    """Deterministic contour order and start points for the reference master."""
    def start_key(item):
        _, rotated = item
        x, y, _ = rotated[0]
        return (round(y), round(x))

    result = []
    for contour in contours:
        result.append(min(_rotations(contour), key=start_key)[1])
    result.sort(key=lambda c: (round(_centre(c)[1]), round(_centre(c)[0])))
    return result


def embolden(contours, amount):
    """Grow every contour ``amount`` units towards the outside of the ink.

    Mitred offset of the control polygon (``offset``) followed by
    ``untangle``, so concave corners do not leave swallowtails. The point
    structure is untouched: masters with the same structure stay compatible.
    """
    if not amount:
        return [list(c) for c in contours]
    return [untangle(c) for c in offset(contours, amount, amount)]


def clean(contours):
    """Union of point contours: removes self-intersections and contacts."""
    return path_contours(union(contours_to_path(contours)))


def rotate(contours, degrees, cx, cy):
    from math import cos, radians, sin
    a = radians(degrees)
    c, s = cos(a), sin(a)
    return transform(contours, (c, s, -s, c, cx - c * cx + s * cy, cy - s * cx - c * cy))


# Growth of the outline from Regular, per master, in the direction of the
# outward normal (x and y components), the same calibration as phase 6
# (scripts/phase6/design.py: distance -11/23 and vertical scale .87).
GROWTH = {300: (-11.0, -9.6), 400: (0.0, 0.0), 700: (23.0, 20.0)}
MARK_GROWTH = {300: (-7.5, -6.5), 400: (0.0, 0.0), 700: (15.0, 12.0)}


def offset(contours, dx, dy, miter_limit=3.0):
    """Offset every contour by (dx, dy) along the outward normal.

    Each edge of the control polygon (on- and off-curve points alike) moves
    by ``(dx * n.x, dy * n.y)``; every point becomes the intersection of its
    two moved edges (a mitre), clamped to ``miter_limit`` times the offset.
    The point structure is kept, so the result interpolates with the input.
    """
    if not dx and not dy:
        return [list(c) for c in contours]
    limit = miter_limit * max(abs(dx), abs(dy))
    out = []
    for contour in contours:
        pts = [complex(x, y) for x, y, _ in contour]
        n = len(pts)
        # Direction of the edge leaving each point, skipping zero-length edges.
        directions = []
        for i in range(n):
            j = (i + 1) % n
            while abs(pts[j] - pts[i]) < 1e-9 and j != i:
                j = (j + 1) % n
            d = pts[j] - pts[i]
            directions.append(d / abs(d) if abs(d) > 1e-9 else 1)
        moved = []
        for i, (x, y, kind) in enumerate(contour):
            t_in, t_out = directions[i - 1], directions[i]
            n_in, n_out = t_in * 1j, t_out * 1j
            o_in = complex(dx * n_in.real, dy * n_in.imag)
            o_out = complex(dx * n_out.real, dy * n_out.imag)
            p = pts[i]
            hit = intersect(p + o_in, t_in, p + o_out, t_out)
            if hit is None or abs(hit - p) > limit:
                hit = p + (o_in + o_out) / 2
            moved.append((hit.real, hit.imag, kind))
        out.append(moved)
    return out


def match_contour(reference, candidates, tolerance=60.0):
    """Best rotation of a candidate contour that matches ``reference`` point by point.

    Returns None when no candidate has the same point types in some rotation,
    or when the mean distance per point exceeds ``tolerance`` units.
    """
    best = None
    kinds = tuple(k for *_, k in reference)
    for candidate in candidates:
        if len(candidate) != len(reference):
            continue
        for _, rotated in _rotations(candidate):
            if tuple(k for *_, k in rotated) != kinds:
                continue
            cost = sum(((x - a) ** 2 + (y - b) ** 2) ** .5 for (x, y, _), (a, b, _) in zip(rotated, reference))
            if best is None or cost < best[0]:
                best = (cost, rotated)
    if best is None or best[0] / len(reference) > tolerance:
        return None
    return best[1]


def _segments_cross(a, b, c, d):
    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    d1, d2, d3, d4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    return d1 * d2 < 0 and d3 * d4 < 0


def untangle(contour, max_points=10):
    """Collapse swallowtails of an offset contour onto their crossing point.

    A swallowtail appears when an offset moves a short edge past its
    neighbours: two edges of the control polygon cross. The points strictly
    between them (the shorter way round, at most ``max_points``) move to the
    crossing, so the point structure is kept and the loop disappears.
    """
    points = [list(p) for p in contour]
    n = len(points)
    for _ in range(4 * n):
        found = None
        for i in range(n):
            a, b = points[i][:2], points[(i + 1) % n][:2]
            for k in range(2, max_points + 2):
                j = (i + k) % n
                if (j + 1) % n == i:
                    break
                c, d = points[j][:2], points[(j + 1) % n][:2]
                if _segments_cross(a, b, c, d):
                    found = (i, j)
                    break
            if found:
                break
        if not found:
            break
        i, j = found
        hit = intersect(complex(*points[i][:2]), complex(*points[(i + 1) % n][:2]) - complex(*points[i][:2]),
                        complex(*points[j][:2]), complex(*points[(j + 1) % n][:2]) - complex(*points[j][:2]))
        if hit is None:
            break
        k = (i + 1) % n
        while k != (j + 1) % n:
            points[k][0], points[k][1] = hit.real, hit.imag
            k = (k + 1) % n
    return [tuple(p) for p in points]


# --- compatible resampling --------------------------------------------------------
#
# Booleans give the same topology in the three masters but may split curves at
# different places, so their point lists differ. ``harmonize`` rebuilds the
# contours of the three masters with one structure: corners (tangent breaks)
# correspond one to one, and each run between two corners is refitted with the
# same number of quadratic segments in every master, each passing through the
# start, the middle and the end of its stretch of the original curve.

CORNER_DEGREES = 22.0
SEGMENT_DEGREES = 20.0


def _simple_segments(contour):
    """Contour as ('line', p0, p1) and ('quad', p0, c, p1) segments."""
    n = len(contour)
    pts = [(complex(x, y), kind is not None) for x, y, kind in contour]
    if not any(on for _, on in pts):
        expanded = []
        for i, (p, _) in enumerate(pts):
            q = pts[(i + 1) % n][0]
            expanded += [(p, False), ((p + q) / 2, True)]
        pts = expanded
        n = len(pts)
    start = next(i for i, (_, on) in enumerate(pts) if on)
    pts = pts[start:] + pts[:start]
    segments = []
    current = pts[0][0]
    offs = []
    for p, on in pts[1:] + [pts[0]]:
        if not on:
            offs.append(p)
            continue
        if not offs:
            segments.append(("line", current, p))
        else:
            ons = [current] + [(a + b) / 2 for a, b in zip(offs, offs[1:])] + [p]
            for k, c in enumerate(offs):
                segments.append(("quad", ons[k], c, ons[k + 1]))
        current, offs = p, []
    return [s for s in segments if abs(s[-1] - s[1]) > 1e-6 or (s[0] == "quad" and abs(s[2] - s[1]) > 1e-6)]


def _tangents(segment):
    if segment[0] == "line":
        d = segment[2] - segment[1]
        return d, d
    _, p0, c, p1 = segment
    t0 = c - p0 if abs(c - p0) > 1e-6 else p1 - p0
    t1 = p1 - c if abs(p1 - c) > 1e-6 else p1 - p0
    return t0, t1


def _angle(u, v):
    import cmath
    if abs(u) < 1e-9 or abs(v) < 1e-9:
        return 0.0
    return abs(math.degrees(cmath.phase(v / u)))


def _sample(segment, steps=16):
    if segment[0] == "line":
        return [segment[1] + (segment[2] - segment[1]) * t / steps for t in range(1, steps + 1)]
    _, p0, c, p1 = segment
    return [(1 - t) ** 2 * p0 + 2 * (1 - t) * t * c + t * t * p1
            for t in (i / steps for i in range(1, steps + 1))]


def _runs(contour):
    """Corner points and the polylines of the runs between them."""
    segments = _simple_segments(contour)
    count = len(segments)
    corners = [i for i in range(count)
               if _angle(_tangents(segments[i - 1])[1], _tangents(segments[i])[0]) > CORNER_DEGREES]
    if not corners:
        # Smooth closed curve: start at the lowest point (then leftmost).
        polyline = [segments[0][1]] + [p for s in segments for p in _sample(s)]
        low = min(range(len(polyline) - 1), key=lambda i: (round(polyline[i].imag, 3), polyline[i].real))
        ring = polyline[low:-1] + polyline[:low + 1]
        return [ring], True
    runs = []
    for a, b in zip(corners, corners[1:] + [corners[0] + count]):
        chunk = [segments[i % count] for i in range(a, b)]
        polyline = [chunk[0][1]] + [p for s in chunk for p in _sample(s)]
        runs.append(polyline)
    return runs, False


def _arc_points(polyline, fractions):
    lengths = [0.0]
    for a, b in zip(polyline, polyline[1:]):
        lengths.append(lengths[-1] + abs(b - a))
    total = lengths[-1] or 1.0
    result = []
    j = 0
    for f in fractions:
        target = f * total
        while j < len(lengths) - 2 and lengths[j + 1] < target:
            j += 1
        span = lengths[j + 1] - lengths[j] or 1.0
        t = (target - lengths[j]) / span
        result.append(polyline[j] + (polyline[j + 1] - polyline[j]) * t)
    return result


def _turning(polyline):
    total = 0.0
    for a, b, c in zip(polyline, polyline[1:], polyline[2:]):
        total += _angle(b - a, c - b)
    return total


def _straight(polyline, tolerance=.6):
    a, b = polyline[0], polyline[-1]
    d = b - a
    if abs(d) < 1e-9:
        return False
    return all(abs(((p - a) * d.conjugate()).imag) / abs(d) <= tolerance for p in polyline)


CORNER_MATCH = 45.0   # corners of two masters closer than this are the same corner


def _polyline(contour):
    """Dense closed polyline of a contour and the indices of its corners."""
    segments = _simple_segments(contour)
    points, corners = [], []
    for i, segment in enumerate(segments):
        if _angle(_tangents(segments[i - 1])[1], _tangents(segment)[0]) > CORNER_DEGREES:
            corners.append(len(points))
        points.append(segment[1])
        points.extend(_sample(segment)[:-1])
    return points, corners


def _nearest(points, target):
    return min(range(len(points)), key=lambda i: abs(points[i] - target))


def _split_points(polylines):
    """Split indices per master.

    Same number of corners everywhere: corners correspond in cyclic order
    (rotation with the least squared distance). Otherwise the union of the
    corners of every master, projected on the others.
    """
    reference, ref_corners = polylines[0]
    counts = {len(corners) for _, corners in polylines}
    if len(counts) == 1 and ref_corners:
        result = [list(ref_corners)]
        size = len(ref_corners)
        for points, corners in polylines[1:]:
            best = min(range(size), key=lambda r: sum(
                abs(points[corners[(k + r) % size]] - reference[ref_corners[k]]) ** 2 for k in range(size)))
            result.append([corners[(k + best) % size] for k in range(size)])
        return result
    union_splits = list(ref_corners)
    for points, corners in polylines[1:]:
        for c in corners:
            p = points[c]
            if not any(abs(reference[s] - p) < CORNER_MATCH for s in union_splits):
                union_splits.append(_nearest(reference, p))
    try:
        return _map_splits(polylines, union_splits)
    except ValueError:
        # A corner that exists in one master only and lands out of order:
        # keep the corners of the reference alone.
        return _map_splits(polylines, list(ref_corners))


def _map_splits(polylines, splits):
    reference = polylines[0][0]
    splits = sorted(set(splits))
    # Merge splits that fall almost on the same place of the reference.
    merged = []
    for s in splits:
        if merged and abs(reference[s] - reference[merged[-1]]) < 4:
            continue
        merged.append(s)
    if len(merged) > 1 and abs(reference[merged[0]] - reference[merged[-1]]) < 4:
        merged.pop()
    if not merged:
        return None
    result = [merged]
    for points, corners in polylines[1:]:
        n = len(points)
        # Project every split on this master (keeps the order), then snap it
        # to a real corner of the master when one is near and the order holds.
        mapped = [_nearest(points, reference[s]) for s in merged]

        def ordered(indices):
            shifted = [(i - indices[0]) % n for i in indices]
            return all(b > a for a, b in zip(shifted, shifted[1:]))

        if not ordered(mapped):
            raise ValueError("corners in a different order")
        for k, s in enumerate(merged):
            p = reference[s]
            for c in sorted((c for c in corners if abs(points[c] - p) < CORNER_MATCH),
                            key=lambda c: abs(points[c] - p)):
                trial = mapped[:k] + [c] + mapped[k + 1:]
                if c not in mapped and ordered(trial):
                    mapped = trial
                    break
        result.append(mapped)
    return result


def harmonize(masters):
    """Same point structure for a list of contour lists (one per master).

    Raises ValueError when the topology differs (contour count) or when the
    corners of the masters cannot be put in correspondence.
    """
    count = len(masters[0])
    if any(len(m) != count for m in masters):
        raise ValueError(f"contour count {[len(m) for m in masters]}")
    # Contour correspondence by closeness of bounds.
    order = [list(range(count))]
    for m in range(1, len(masters)):
        remaining = list(range(count))
        mapping = []
        for i in range(count):
            box = bounds(masters[0][i:i + 1])
            j = min(remaining, key=lambda j: sum((u - v) ** 2 for u, v in zip(box, bounds(masters[m][j:j + 1]))))
            remaining.remove(j)
            mapping.append(j)
        order.append(mapping)
    final = [[] for _ in masters]
    for i in range(count):
        polylines = [_polyline(masters[m][order[m][i]]) for m in range(len(masters))]
        splits = _split_points(polylines)
        runs_per_master = []
        for m, (points, _) in enumerate(polylines):
            n = len(points)
            if splits is None:
                low = min(range(n), key=lambda k: (round(points[k].imag, 3), points[k].real))
                runs_per_master.append([points[low:] + points[:low + 1]])
            else:
                own = list(splits[m])
                for k in range(1, len(own)):  # unwrap into an increasing sequence
                    while own[k] <= own[k - 1]:
                        own[k] += n
                runs_per_master.append([[points[k % n] for k in range(a, b + 1)]
                                        for a, b in zip(own, own[1:] + [own[0] + n])])
        contours = [[] for _ in masters]
        for r in range(len(runs_per_master[0])):
            group = [runs[r] for runs in runs_per_master]
            if all(_straight(p) for p in group):
                for m, p in enumerate(group):
                    contours[m].append((p[-1], "line"))
                continue
            pieces = max(1, max(math.ceil(_turning(p) / SEGMENT_DEGREES) for p in group))
            for m, p in enumerate(group):
                marks = _arc_points(p, [k / (2 * pieces) for k in range(2 * pieces + 1)])
                for k in range(pieces):
                    p0, mid, p1 = marks[2 * k], marks[2 * k + 1], marks[2 * k + 2]
                    contours[m].append((2 * mid - (p0 + p1) / 2, None))
                    contours[m].append((p1, "qcurve"))
        for m in range(len(masters)):
            final[m].append([(p.real, p.imag, kind) for p, kind in contours[m]])
    return final


PRUNE_DISTANCE = 3.0   # a segment this short is noise
SPIKE_LENGTH = 8.0     # a segment this short that turns back is a spike
COLLAPSED_SPAN = 12.0  # a segment collapsed in one master is dropped if this short in all


def _prune_once(contours):
    """Index of one droppable on-curve point (with its off-curves), or None."""
    reference = contours[0]
    on = [i for i, p in enumerate(reference) if p[2]]
    if len(on) <= 3:
        return None
    for k, i in enumerate(on):
        p, q = on[k - 1], on[(k + 1) % len(on)]
        span = [j % len(reference) for j in range(p + 1, i + 1 if i > p else i + 1 + len(reference))]
        def within(c, limit):
            return all(math.dist(c[j][:2], c[p][:2]) < limit for j in span)

        # Degenerate everywhere, or collapsed in one master (a crotch fillet
        # that closes in Bold) and still tiny in the others.
        short = all(within(c, PRUNE_DISTANCE) for c in contours) or (
            any(within(c, PRUNE_DISTANCE) for c in contours) and all(within(c, COLLAPSED_SPAN) for c in contours))

        def spike(c):
            a, b, d = complex(*c[p][:2]), complex(*c[i][:2]), complex(*c[q][:2])
            u, v = b - a, d - b
            if not u or not v or abs(u) >= SPIKE_LENGTH:
                return False
            return (u.real * v.real + u.imag * v.imag) < -.5 * abs(u) * abs(v)

        if short or all(spike(c) for c in contours):
            return span
    return None


def prune(masters):
    """Remove zero-length segments and spikes from compatible contour lists.

    A segment is dropped only when it is degenerate in every master, so the
    structure stays compatible. FontForge reports such segments (and the
    contacts they make after rounding) as self-intersections.
    """
    if len({signature(m) for m in masters}) != 1:
        return masters  # incompatible: build_results reports it
    result = [[] for _ in masters]
    for index in range(len(masters[0])):
        contours = [list(m[index]) for m in masters]
        while (span := _prune_once(contours)) is not None:
            contours = [[p for j, p in enumerate(c) if j not in span] for c in contours]
        for m, contour in enumerate(contours):
            result[m].append(contour)
    return result


SPREAD_STEP = 2.5   # spacing for points that a master collapses onto one place


def spread(contours):
    """Separate runs of coincident points along the edge that follows them.

    A crotch fillet that is a curve in Light and Regular can collapse onto one
    place in Bold; the points must stay (compatibility), but coincident points
    make zero-length segments. They are laid along the next edge, a few units
    apart, which keeps the shape and leaves no degenerate segment.
    """
    result = []
    for contour in contours:
        points = list(contour)
        size = len(points)
        i = 0
        while i < size:
            j = i
            while j + 1 < i + size and math.dist(points[(j + 1) % size][:2], points[i % size][:2]) < 1.0:
                j += 1
            if j > i:
                start = complex(*points[i % size][:2])
                after = complex(*points[(j + 1) % size][:2])
                direction = after - start
                count = j - i + 1
                step = min(SPREAD_STEP, abs(direction) / (count + 1)) if abs(direction) else 0
                unit = direction / abs(direction) if abs(direction) else 0
                for k in range(count):
                    x, y, kind = points[(i + k) % size]
                    p = start + unit * step * k
                    points[(i + k) % size] = (p.real, p.imag, kind)
            i = j + 1
        result.append(points)
    return result
