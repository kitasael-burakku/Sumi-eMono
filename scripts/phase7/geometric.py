"""Deterministic generators for Box Drawing, Block Elements and Braille.

All three blocks keep the same outline in the Light, Regular and Bold masters
(weight-invariant geometry): the line weight of a box drawing character is part
of its meaning, terminal grids must join at every weight, and Braille dots must
never merge. The cell is the full typographic cell of Sumi eMono:
x 0..600 and y -240..790 (descender to ascender, line gap 0).
"""
from math import cos, pi, sin
import unicodedata

import pathops

from phase7.strokes import contours_to_path, path_contours

LEFT, RIGHT, BOTTOM, TOP = 0, 600, -240, 790
CX, CY = 300, 275  # centre of the cell
WIDTH, HEIGHT = RIGHT - LEFT, TOP - BOTTOM

LIGHT = 80     # light line, ~ the Regular hyphen
HEAVY = 160    # heavy line, twice the light line
GAP = 80       # space between the two strokes of a double line
D = (GAP + LIGHT) / 2  # centre of a double stroke from the line centre
DASH_GAP = {2: 140, 3: 100, 4: 70}  # gap per dash count on a 600 cell
ARC_RADIUS = 220
BRAILLE_RADIUS = 60

NONE, L, H, DBL = 0, 1, 2, 3
WEIGHTS = {"LIGHT": L, "SINGLE": L, "HEAVY": H, "DOUBLE": DBL}
DIRECTIONS = {"UP": ("up",), "DOWN": ("down",), "LEFT": ("left",), "RIGHT": ("right",),
              "HORIZONTAL": ("left", "right"), "VERTICAL": ("up", "down")}
ARMS = ("left", "up", "right", "down")


def rect(x0, y0, x1, y1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    return [[(x0, y0, "line"), (x0, y1, "line"), (x1, y1, "line"), (x1, y0, "line")]]


def path_of(*contour_lists):
    path = pathops.Path()
    for contours in contour_lists:
        contours_to_path(contours, path)
    return path


def op(a, b, operation):
    return pathops.op(a, b, operation, fix_winding=True, keep_starting_points=False)


def solid(path):
    path.simplify(fix_winding=True, keep_starting_points=False)
    return path


CELL = path_of(rect(LEFT, BOTTOM, RIGHT, TOP))


def clip(path):
    return op(path, CELL, pathops.PathOp.INTERSECTION)


# --------------------------------------------------------------------------
# Box Drawing

def parse_box_name(name):
    """Arm weights {left, up, right, down} from an official Unicode name."""
    words = name.removeprefix("BOX DRAWINGS ").split()
    groups = [[]]
    for word in words:
        if word == "AND":
            groups.append([])
        else:
            groups[-1].append(word)
    default = None
    arms = dict.fromkeys(ARMS, NONE)
    for index, group in enumerate(groups):
        weights = [WEIGHTS[w] for w in group if w in WEIGHTS]
        if len(weights) > 1:
            raise ValueError(name)
        weight = weights[0] if weights else default
        if index == 0:
            default = weight
        if weight is None:
            raise ValueError(name)
        for word in group:
            for arm in DIRECTIONS.get(word, ()):
                arms[arm] = weight
    return arms


def box_spec(codepoint):
    name = unicodedata.name(chr(codepoint))
    if "DASH" in name:
        count = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[name.split()[3]]
        return ("dash", WEIGHTS[name.split()[2]], count, name.endswith("VERTICAL"))
    if "ARC" in name:
        return ("arc", name.removeprefix("BOX DRAWINGS LIGHT ARC "))
    if "DIAGONAL" in name:
        return ("diagonal", name.removeprefix("BOX DRAWINGS LIGHT DIAGONAL "))
    return ("arms", parse_box_name(name))


def thickness(weight):
    return {L: LIGHT, H: HEAVY}[weight]


def arm_rect(arm, start, extent_width):
    """Rectangle for an arm from the cell edge to the coordinate ``start``
    measured along the arm axis (x for horizontal, y for vertical)."""
    half = extent_width / 2
    if arm == "left":
        return rect(LEFT - 10, CY - half, start, CY + half)
    if arm == "right":
        return rect(start, CY - half, RIGHT + 10, CY + half)
    if arm == "down":
        return rect(CX - half, BOTTOM - 10, CX + half, start)
    return rect(CX - half, start, CX + half, TOP + 10)


OPPOSITE = {"left": "right", "right": "left", "up": "down", "down": "up"}
HORIZONTAL_ARMS = ("left", "right")


def perpendicular(arm):
    return ("up", "down") if arm in HORIZONTAL_ARMS else ("left", "right")


def box_arms(arms):
    """Outline for a junction described by four arm weights."""
    doubles = [a for a in ARMS if arms[a] == DBL]
    tube_rects = []
    for arm in doubles:
        if arms[OPPOSITE[arm]] == DBL:
            reach = None  # the tube passes straight through the centre
        elif any(arms[p] == DBL for p in perpendicular(arm)):
            reach = D  # corner: the tube enters the junction by its half width
        else:
            reach = 0  # closed end at the centre
        tube_rects.append((arm, reach))

    def tube(margin):
        contours = []
        for arm, reach in tube_rects:
            half = D + margin
            centre = CX if arm in HORIZONTAL_ARMS else CY
            if reach is None:
                start = centre
            elif arm in ("right", "up"):
                start = centre - reach - margin
            else:
                start = centre + reach + margin
            contours += arm_rect(arm, start, 2 * half)
        return solid(path_of(contours)) if contours else pathops.Path()

    outer, inner = tube(LIGHT / 2), tube(-LIGHT / 2)
    walls = op(outer, inner, pathops.PathOp.DIFFERENCE) if doubles else pathops.Path()

    singles = [a for a in ARMS if arms[a] in (L, H)]
    lines = pathops.Path()
    for arm in singles:
        cross = [thickness(arms[p]) for p in perpendicular(arm) if arms[p] in (L, H)]
        cross += [2 * D + LIGHT for p in perpendicular(arm) if arms[p] == DBL]
        overlap = max(cross, default=0) / 2
        centre = CX if arm in HORIZONTAL_ARMS else CY
        start = centre - overlap if arm in ("right", "up") else centre + overlap
        piece = path_of(arm_rect(arm, start, thickness(arms[arm])))
        # A single line that ends at a double line stops at its near wall.
        if doubles and arms[OPPOSITE[arm]] not in (L, H):
            piece = op(piece, inner, pathops.PathOp.DIFFERENCE)
        lines = op(lines, piece, pathops.PathOp.UNION)
    return path_contours(clip(op(walls, lines, pathops.PathOp.UNION)))


def box_dash(weight, count, vertical):
    width = thickness(weight)
    contours = []
    length = HEIGHT if vertical else WIDTH
    gap = DASH_GAP[count] * length / WIDTH
    for k in range(count):
        a = round(k * length / count + gap / 2)
        b = round((k + 1) * length / count - gap / 2)
        if vertical:
            contours += rect(CX - width / 2, BOTTOM + a, CX + width / 2, BOTTOM + b)
        else:
            contours += rect(LEFT + a, CY - width / 2, LEFT + b, CY + width / 2)
    return contours


def circle_contour(cx, cy, r, segments=8):
    """Clockwise circle made of quadratic segments."""
    points = []
    step = 2 * pi / segments
    control = r / cos(step / 2)
    for k in range(segments):
        angle = -k * step  # clockwise in a y-up system
        mid = angle - step / 2
        points.append((cx + r * cos(angle), cy + r * sin(angle), "qcurve"))
        points.append((cx + control * cos(mid), cy + control * sin(mid), None))
    return points


def box_arc(kind):
    """Rounded corner. ``kind`` is e.g. 'DOWN AND RIGHT'."""
    vertical, horizontal = kind.split(" AND ")
    sx = 1 if horizontal == "RIGHT" else -1
    sy = 1 if vertical == "UP" else -1
    r = ARC_RADIUS
    ox, oy = CX + sx * r, CY + sy * r  # arc centre
    ring = op(path_of([circle_contour(ox, oy, r + LIGHT / 2, 16)]),
              path_of([circle_contour(ox, oy, r - LIGHT / 2, 16)]), pathops.PathOp.DIFFERENCE)
    quadrant = path_of(rect(ox, oy, ox - sx * (r + LIGHT), oy - sy * (r + LIGHT)))
    arc = op(ring, quadrant, pathops.PathOp.INTERSECTION)
    h = path_of(rect(ox, CY - LIGHT / 2, RIGHT + 10 if sx > 0 else LEFT - 10, CY + LIGHT / 2))
    v = path_of(rect(CX - LIGHT / 2, oy, CX + LIGHT / 2, TOP + 10 if sy > 0 else BOTTOM - 10))
    shape = op(op(arc, h, pathops.PathOp.UNION), v, pathops.PathOp.UNION)
    return path_contours(clip(shape))


def diagonal(x0, y0, x1, y1, width):
    dx, dy = x1 - x0, y1 - y0
    length = (dx * dx + dy * dy) ** .5
    ux, uy = dx / length, dy / length
    nx, ny = -uy * width / 2, ux * width / 2
    ex, ey = ux * 200, uy * 200  # extend past the cell, then clip
    a = (x0 - ex, y0 - ey)
    b = (x1 + ex, y1 + ey)
    return [[(a[0] + nx, a[1] + ny, "line"), (b[0] + nx, b[1] + ny, "line"),
             (b[0] - nx, b[1] - ny, "line"), (a[0] - nx, a[1] - ny, "line")]]


def box_diagonal(kind):
    rising = diagonal(LEFT, BOTTOM, RIGHT, TOP, LIGHT)
    falling = diagonal(LEFT, TOP, RIGHT, BOTTOM, LIGHT)
    parts = {"UPPER RIGHT TO LOWER LEFT": [rising], "UPPER LEFT TO LOWER RIGHT": [falling],
             "CROSS": [rising, falling]}[kind]
    return path_contours(clip(solid(path_of(*parts))))


def box_drawing(codepoint):
    spec = box_spec(codepoint)
    if spec[0] == "dash":
        return box_dash(*spec[1:])
    if spec[0] == "arc":
        return box_arc(spec[1])
    if spec[0] == "diagonal":
        return box_diagonal(spec[1])
    arms = spec[1]
    if sum(1 for a in ARMS if arms[a]) == 1:
        return half_line(arms)
    return box_arms(arms)


def half_line(arms):
    """A single arm from the edge to the centre (U+2574..U+257B)."""
    (arm,) = [a for a in ARMS if arms[a]]
    centre = CX if arm in HORIZONTAL_ARMS else CY
    return path_contours(clip(path_of(arm_rect(arm, centre, thickness(arms[arm])))))


# --------------------------------------------------------------------------
# Block Elements

def eighth_y(k):
    """Rounded boundaries of vertical eighths in the 1030-unit cell."""
    return BOTTOM + int(HEIGHT * k / 8 + .5)


def eighth_x(k):
    return LEFT + WIDTH * k // 8


QUADRANTS = {"UPPER LEFT": (LEFT, CY, CX, TOP), "UPPER RIGHT": (CX, CY, RIGHT, TOP),
             "LOWER LEFT": (LEFT, BOTTOM, CX, CY), "LOWER RIGHT": (CX, BOTTOM, RIGHT, CY)}

SHADE_COLUMNS, SHADE_ROWS = 6, 10  # 100 x 103 unit squares, even counts tile


def shade_cells(predicate):
    w, h = WIDTH // SHADE_COLUMNS, HEIGHT // SHADE_ROWS
    contours = []
    for j in range(SHADE_ROWS):
        for i in range(SHADE_COLUMNS):
            if predicate(i, j):
                contours += rect(LEFT + i * w, BOTTOM + j * h, LEFT + (i + 1) * w, BOTTOM + (j + 1) * h)
    return contours


def block_eighths(name):
    """Number of eighths in a fractional block name (quarters count twice)."""
    words = name.split()
    count = {"ONE": 1, "THREE": 3, "FIVE": 5, "SEVEN": 7}[words[1]]
    return count * 2 if words[2].startswith("QUARTER") else count


def block_element(codepoint):
    name = unicodedata.name(chr(codepoint))
    words = name.split()
    if name == "FULL BLOCK":
        return rect(LEFT, BOTTOM, RIGHT, TOP)
    if name == "UPPER HALF BLOCK":
        return rect(LEFT, CY, RIGHT, TOP)
    if name == "LOWER HALF BLOCK":
        return rect(LEFT, BOTTOM, RIGHT, CY)
    if name == "LEFT HALF BLOCK":
        return rect(LEFT, BOTTOM, CX, TOP)
    if name == "RIGHT HALF BLOCK":
        return rect(CX, BOTTOM, RIGHT, TOP)
    if len(words) == 4 and words[2].startswith(("EIGHTH", "QUARTER")):
        n = block_eighths(name)
        if words[0] == "LOWER":
            return rect(LEFT, BOTTOM, RIGHT, eighth_y(n))
        if words[0] == "UPPER":
            return rect(LEFT, eighth_y(8 - n), RIGHT, TOP)
        if words[0] == "LEFT":
            return rect(LEFT, BOTTOM, eighth_x(n), TOP)
        if words[0] == "RIGHT":
            return rect(eighth_x(8 - n), BOTTOM, RIGHT, TOP)
    if name == "LIGHT SHADE":
        return shade_cells(lambda i, j: i % 2 == 0 and j % 2 == 0)
    if name == "MEDIUM SHADE":
        return shade_cells(lambda i, j: (i + j) % 2 == 0)
    if name == "DARK SHADE":
        holes = path_of(shade_cells(lambda i, j: i % 2 == 1 and j % 2 == 1))
        return path_contours(op(path_of(rect(LEFT, BOTTOM, RIGHT, TOP)), holes, pathops.PathOp.DIFFERENCE))
    if name.startswith("QUADRANT "):
        parts = name.removeprefix("QUADRANT ").split(" AND ")
        return path_contours(solid(path_of(*(rect(*QUADRANTS[p]) for p in parts))))
    raise ValueError(name)


def block_coverage(codepoint):
    """Expected ink fraction of each block element."""
    name = unicodedata.name(chr(codepoint))
    if name.startswith("QUADRANT "):
        return len(name.removeprefix("QUADRANT ").split(" AND ")) / 4
    if "SHADE" in name:
        return {"LIGHT": .25, "MEDIUM": .5, "DARK": .75}[name.split()[0]]
    if name == "FULL BLOCK":
        return 1
    if "HALF" in name:
        return .5
    return block_eighths(name) / 8


# --------------------------------------------------------------------------
# Braille Patterns

BRAILLE_X = (LEFT + WIDTH // 4, LEFT + 3 * WIDTH // 4)
BRAILLE_Y = tuple(BOTTOM + int(HEIGHT * (2 * k + 1) / 8 + .5) for k in range(4))  # bottom..top
# Dot n (1..8) -> (column, row from top). Standard numbering:
#   1 4
#   2 5
#   3 6
#   7 8
BRAILLE_DOTS = {1: (0, 0), 2: (0, 1), 3: (0, 2), 4: (1, 0), 5: (1, 1), 6: (1, 2), 7: (0, 3), 8: (1, 3)}


def braille_dots(codepoint):
    """Dot numbers raised in a Braille pattern: bit n-1 of (cp - 0x2800)."""
    bits = codepoint - 0x2800
    return tuple(n for n in range(1, 9) if bits >> (n - 1) & 1)


def braille_centre(dot):
    column, row = BRAILLE_DOTS[dot]
    return BRAILLE_X[column], BRAILLE_Y[3 - row]


def braille(codepoint):
    return [circle_contour(*braille_centre(dot), BRAILLE_RADIUS) for dot in braille_dots(codepoint)]
