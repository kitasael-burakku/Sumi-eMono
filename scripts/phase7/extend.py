"""Write the phase 7 glyphs into the editable 0.007 masters.

``--initialize`` copies the approved 0.006 UFOs to ``sources/phase7`` once.
``generate`` (the default) rebuilds only the glyphs registered by phase 7, the
anchors and code points added to 0.006 glyphs, ``lib.plist``, ``features.fea``
and the 0.007 names. The 183 approved outlines are never rewritten.

Every file written here is recorded with its SHA-256 in
``sources/phase7/generated.json``. A later run refuses to overwrite a file
whose content changed since (a hand edit) unless ``--force`` is given.
"""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
import plistlib
import shutil
import sys
from types import SimpleNamespace
from xml.etree import ElementTree as ET

from fontTools.ufoLib import UFOReader
from fontTools.ufoLib.filenames import userNameToFileName
from fontTools.ufoLib.glifLib import writeGlyphToString

from build_font import LIGATURE_KEY, OPERATOR_KEY, ROOT
from phase7 import strokes
from phase7.context import ANCHOR_ADDITIONS, ORDER, PHASE6, REGISTRY, STYLE, UNICODE_ADDITIONS, Master
from phase7.features import features_text, operator_boundaries

SOURCE = ROOT / "sources/phase7"
RECORD = SOURCE / "generated.json"
FAMILY = "Sumi eMono 007 Experimental"
PS = "Sumi-eMono-007Experimental"
VERSION = "0.007"
# 7K.1: usWinAscent raised from 790 to the geometric maximum of the family
# (head.yMax 803 in Bold, ĥ), so that Windows GDI does not clip any glyph. The
# line metrics (sTypo*, hhea, USE_TYPO_METRICS) do not change; the evaluation
# with every bench available is build/phase7k1/winascent.json.
WIN_ASCENT = 803


def load_registry():
    # Import order defines the glyph order of the new glyphs.
    import phase7.glyphs_marks  # noqa: F401
    import phase7.glyphs_latin  # noqa: F401
    import phase7.glyphs_greek  # noqa: F401
    import phase7.glyphs_symbols  # noqa: F401
    import phase7.glyphs_geometric  # noqa: F401
    import phase7.glyphs_overlay  # noqa: F401  (7K.1: appended last, 7K order kept)
    apply_aliases()
    return REGISTRY


def apply_aliases():
    """Canonical singletons share the glyph of their NFC target (Unicode 16.0.0).

    U+037E → ; (0.006), U+0387 → · (0.006), U+2126 → Ω, U+212B → Å: the code
    point is added to the glyph of the target, never drawn twice.
    """
    from dataclasses import replace

    from phase7.context import existing
    from phase7.repertoire import ALIASES
    approved = existing()
    for alias, target in ALIASES.items():
        if target in approved:
            name = approved[target]
            if alias not in UNICODE_ADDITIONS.get(name, ()):
                UNICODE_ADDITIONS[name] = tuple(UNICODE_ADDITIONS.get(name, ())) + (alias,)
            continue
        name = next(spec.name for spec in REGISTRY.values() if target in spec.unicodes)
        spec = REGISTRY[name]
        if alias not in spec.unicodes:
            REGISTRY[name] = replace(spec, unicodes=spec.unicodes + (alias,))


def ufo(weight, root=SOURCE):
    return root / f"Sumi-eMono-{STYLE[weight]}.ufo"


def initialize():
    if (SOURCE / "Sumi-eMono.designspace").exists():
        raise SystemExit("sources/phase7 already exists; it is edited in place")
    SOURCE.mkdir(parents=True, exist_ok=True)
    for weight in STYLE:
        shutil.copytree(ufo(weight, PHASE6), ufo(weight))
    text = (PHASE6 / "Sumi-eMono.designspace").read_text("utf-8")
    text = text.replace("Sumi eMono 006 Experimental", FAMILY).replace("Sumi-eMono-006Experimental", PS)
    (SOURCE / "Sumi-eMono.designspace").write_text(text, "utf-8")


# ---------------------------------------------------------------------------
# Building the three masters

DERIVED = []   # glyphs whose Light/Bold come from the Regular by offset
EXTRA_DERIVED = []  # glyphs whose separate contours (reduced digits) are derived
SOURCES = {}   # glyph -> weight -> indices of contours offset from the Regular


def derive(name, regular, result, weight):
    """Light/Bold outline with the point structure of the Regular.

    Every Regular contour for which the master's own drawing has a compatible
    contour nearby (counters, dots, approved parts, separate strokes) takes
    that contour; the rest are offset from the Regular by the calibrated
    growth. ``SOURCES[name][weight]`` records which contours were offset.
    """
    growth = (strokes.MARK_GROWTH if regular.derive_kind == "mark" else strokes.GROWTH)[weight]
    factor = 1.0 if regular.derive is None else regular.derive
    offset = strokes.offset(regular.contours, growth[0] * factor, growth[1] * factor)
    own = result.contours
    if regular.keep_y:
        x0, y0, x1, y1 = strokes.bounds(offset)
        _, ry0, _, ry1 = strokes.bounds(regular.contours)
        offset = strokes.remap_y(offset, y0, y1, ry0, ry1)
        if own:
            ox0, oy0, ox1, oy1 = strokes.bounds(own)
            own = strokes.remap_y(own, oy0, oy1, ry0, ry1)
    contours, derived = [], []
    remaining = list(own)
    for index, (reference, moved) in enumerate(zip(regular.contours, offset)):
        match = strokes.match_contour(reference, remaining)
        if match is not None:
            remaining = [c for c in remaining if not _same(c, match)]
            contours.append(match)
        else:
            contours.append(strokes.untangle(moved))
            derived.append(index)
    SOURCES.setdefault(name, {})[weight] = derived
    return strokes.rounded(contours)


def derive_extra(reference, own):
    """Separate contours of a weight offset from the Regular ones.

    The growth is the isotropic offset whose ink area equals the area of the
    master's own drawing (reduced digits have no calibrated growth of their own).
    """
    wanted = sum(strokes.signed_area(c) for c in own)
    low, high = -30.0, 30.0
    for _ in range(40):
        middle = (low + high) / 2
        area = sum(strokes.signed_area(c) for c in strokes.offset(reference, middle, middle))
        if (area - wanted) * (1 if wanted > 0 else -1) < 0:
            low = middle
        else:
            high = middle
    return [strokes.untangle(c) for c in strokes.offset(reference, low, low)]


def _same(contour, rotated):
    return len(contour) == len(rotated) and sorted(contour) == sorted(rotated)


METHOD = {}    # glyph -> how Light/Bold were made compatible with the Regular
FITTED = {}    # glyph -> weight -> horizontal factor applied to keep the ink in the cell


def _own(result, reference):
    contours = result.contours
    if result.keep_y and contours:
        x0, y0, x1, y1 = strokes.bounds(contours)
        _, ry0, _, ry1 = strokes.bounds(reference)
        contours = strokes.remap_y(contours, y0, y1, ry0, ry1)
    return contours


def compatible_outlines(name, spec, masters):
    """Give Light and Bold the point structure of the Regular.

    1. "invariante": the Regular outline in the three masters.
    2. "alineado": each master's own drawing, reordered point by point.
    3. "armonizado": the three own drawings resampled to one structure
       (same contours and corners, same segments per run).
    4. "derivado": what still differs is offset from the Regular by the
       calibrated growth (contours that match keep the own drawing).
    """
    regular = masters[400].results[name]
    reference = strokes.canonical(regular.contours)
    if spec.wght == "invariante":
        regular.contours = strokes.rounded(reference)
        for weight in (300, 700):
            masters[weight].results[name].contours = strokes.rounded(reference)
        return "invariante"
    own = {weight: _own(masters[weight].results[name], reference) for weight in (300, 700)}
    try:
        aligned = {weight: strokes.align(reference, own[weight]) for weight in (300, 700)}
    except ValueError:
        aligned = None
    if aligned:
        regular.contours = strokes.rounded(reference)
        for weight in (300, 700):
            masters[weight].results[name].contours = strokes.rounded(aligned[weight])
        return "alineado"
    try:
        r, l, b = strokes.harmonize([reference, own[300], own[700]])
        regular.contours = strokes.rounded(strokes.canonical(r))
        for weight, contours in ((300, l), (700, b)):
            masters[weight].results[name].contours = strokes.rounded(
                strokes.align(strokes.canonical(r), contours))
        return "armonizado"
    except ValueError:
        pass
    regular.contours = reference
    for weight in (300, 700):
        result = masters[weight].results[name]
        result.contours = derive(name, regular, result, weight)
    regular.contours = strokes.rounded(reference)
    DERIVED.append(name)
    return "derivado"


CELL = (0, 600)
FIT = (8, 592)


def fit_cell(name, spec, masters):
    """Squeeze drawn glyphs whose ink leaves the 600-unit cell in a master.

    The approved glyphs stay within 0..585. A new glyph that crosses 0 or 600
    in some master is scaled horizontally about its centre, in that master
    only, until it spans at most 8..592 (an affine change: the point
    structure is kept). Geometric glyphs (box drawing, blocks) and
    composites are left alone; every factor is recorded in FITTED.
    """
    if spec.wght == "invariante":
        return
    for weight in ORDER:
        result = masters[weight].results[name]
        if not result.contours or result.components or result.width != 600:
            continue
        x0, _, x1, _ = strokes.bounds(result.contours)
        if x0 >= CELL[0] and x1 <= CELL[1]:
            continue
        centre = (x0 + x1) / 2
        factor = min(1.0, (centre - FIT[0]) / (centre - x0) if x0 < CELL[0] else 1.0,
                     (FIT[1] - centre) / (x1 - centre) if x1 > CELL[1] else 1.0)
        result.contours = strokes.rounded(strokes.transform(result.contours,
                                                            (factor, 0, 0, 1, centre * (1 - factor), 0)))
        result.anchors = {k: (round(centre + (x - centre) * factor), y) for k, (x, y) in result.anchors.items()}
        FITTED.setdefault(name, {})[weight] = round(factor, 4)


def build_results():
    """Run every builder in the three masters and make them compatible.

    Light and Bold take their own result when it is point-compatible with the
    Regular (components, approved outlines transformed without booleans).
    Drawn glyphs and booleans are derived from the Regular by the calibrated
    normal offset, which keeps the point structure by construction.
    """
    load_registry()
    masters = {w: Master(w) for w in ORDER}
    for weight in ORDER:
        masters[weight].regular = masters[400]
        for name in REGISTRY:
            masters[weight].result(name)
    errors = []
    DERIVED.clear()
    EXTRA_DERIVED.clear()
    METHOD.clear()
    FITTED.clear()
    for name, spec in REGISTRY.items():
        regular = masters[400].results[name]
        if regular.contours:
            METHOD[name] = compatible_outlines(name, spec, masters)
        if regular.extra:
            extra = strokes.canonical(regular.extra)
            own = {}
            try:
                own = {w: strokes.align(extra, masters[w].results[name].extra) for w in (300, 700)}
            except ValueError:
                try:
                    extra, own[300], own[700] = strokes.harmonize(
                        [extra, masters[300].results[name].extra, masters[700].results[name].extra])
                except ValueError:
                    own = {w: derive_extra(extra, masters[w].results[name].extra) for w in (300, 700)}
                    EXTRA_DERIVED.append(name)
            for weight in own:
                other = masters[weight].results[name]
                other.contours = other.contours + strokes.rounded(own[weight])
            regular.contours = regular.contours + strokes.rounded(extra)
            for weight in ORDER:
                masters[weight].results[name].extra = []
        fit_cell(name, spec, masters)
        if regular.contours:
            weights = (400, 300, 700)
            pruned = strokes.prune([masters[w].results[name].contours for w in weights])
            for weight, contours in zip(weights, pruned):
                masters[weight].results[name].contours = strokes.rounded(strokes.spread(contours))
    # Composites are assembled from anchors: rebuild them now that fit_cell may
    # have moved the anchors of their bases, so that a precomposed glyph and
    # the GPOS placement of its decomposed sequence stay identical.
    composites = [name for name in REGISTRY if masters[400].results[name].components]
    for weight in ORDER:
        for name in composites:
            masters[weight].results.pop(name)
    for weight in ORDER:
        for name in composites:
            masters[weight].result(name)
    for name in REGISTRY:
        regular = masters[400].results[name]
        for weight in (300, 700):
            other = masters[weight].results[name]
            if [c[0] for c in other.components] != [c[0] for c in regular.components]:
                errors.append(f"{name}: components differ between masters")
            if set(other.anchors) != set(regular.anchors):
                errors.append(f"{name}: anchors differ between masters")
            if strokes.signature(other.contours) != strokes.signature(regular.contours):
                errors.append(f"{name} ({STYLE[weight]}): point structure differs")
    if errors:
        raise SystemExit("Incompatible masters:\n  " + "\n  ".join(errors))
    return masters


# ---------------------------------------------------------------------------
# Writing

class GlyphObject:
    def __init__(self, name, spec, result):
        self.name = name
        self.width = result.width
        self.unicodes = list(spec.unicodes)
        self.anchors = [{"name": k, "x": _num(x), "y": _num(y)} for k, (x, y) in sorted(result.anchors.items())]
        self.lib = {}
        self._result = result

    def drawPoints(self, pen):
        for contour in self._result.contours:
            pen.beginPath()
            for x, y, kind in contour:
                pen.addPoint((x, y), segmentType=kind)
            pen.endPath()
        for component in self._result.components:
            base, dx, dy, *rest = component
            xx, xy, yx, yy = rest[0] if rest else (1, 0, 0, 1)
            pen.addComponent(base, (xx, xy, yx, yy, _num(dx), _num(dy)))


def _num(value):
    rounded = round(value)
    return rounded if abs(value - rounded) < 1e-9 else round(value, 2)


def old_glif(weight, name, filename, master):
    """0.006 GLIF plus the anchors and code points added by phase 7."""
    root = ET.fromstring((ufo(weight, PHASE6) / "glyphs" / filename).read_bytes())
    extra_unicodes = UNICODE_ADDITIONS.get(name, ())
    extra_anchors = ANCHOR_ADDITIONS[name](master) if name in ANCHOR_ADDITIONS else {}
    if not extra_unicodes and not extra_anchors:
        return None
    position = list(root).index(root.find("advance")) + 1 + len(root.findall("unicode"))
    for cp in extra_unicodes:
        node = ET.Element("unicode", {"hex": f"{cp:04X}"})
        root.insert(position, node)
        position += 1
    position = max(i for i, child in enumerate(root) if child.tag in ("advance", "unicode", "anchor")) + 1
    for anchor, (x, y) in sorted(extra_anchors.items()):
        root.insert(position, ET.Element("anchor", {"x": str(_num(x)), "y": str(_num(y)), "name": anchor}))
        position += 1
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"


class Recorder:
    def __init__(self, force, check=False):
        self.force = force
        self.check = check
        self.record = json.loads(RECORD.read_text("utf-8")) if RECORD.exists() else {}
        self.skipped = []
        self.differences = []

    def write(self, path, data):
        key = str(path.relative_to(SOURCE))
        if self.check:
            if not path.exists() or path.read_bytes() != data:
                self.differences.append(key)
            return
        if path.exists():
            current = sha256(path.read_bytes()).hexdigest()
            original = self.record.get(key)
            if original is not None and current != original and not self.force:
                self.skipped.append(key)
                return
            if original is None and not self.force and not self._phase6_copy(path, key):
                self.skipped.append(key)
                return
        path.write_bytes(data)
        self.record[key] = sha256(data).hexdigest()

    @staticmethod
    def _phase6_copy(path, key):
        source = PHASE6 / key
        return source.exists() and source.read_bytes() == path.read_bytes()

    def save(self):
        if self.check:
            return
        RECORD.write_text(json.dumps(dict(sorted(self.record.items())), indent=1, ensure_ascii=False) + "\n", "utf-8")


def write_masters(masters, force=False, check=False):
    recorder = Recorder(force, check)
    for weight in STYLE:
        master = masters[weight]
        target = ufo(weight)
        reader = UFOReader(ufo(weight, PHASE6))
        old_contents = reader.getGlyphSet().contents
        lib = reader.readLib()
        old_order = list(lib["public.glyphOrder"])
        new_order = [name for name in REGISTRY if not master.is_old(name)]
        contents = dict(old_contents)
        taken = {filename.lower() for filename in contents.values()}
        for name in new_order:
            spec = REGISTRY[name]
            filename = contents.get(name) or userNameToFileName(name, taken, suffix=".glif")
            taken.add(filename.lower())
            contents[name] = filename
            data = writeGlyphToString(name, GlyphObject(name, spec, master.results[name]),
                                      GlyphObject(name, spec, master.results[name]).drawPoints,
                                      formatVersion=2, validate=True)
            if "<advance" not in data:  # glifLib omits a zero advance; the compiler needs it
                head, tail = data.split(">", 2)[:2], data.split(">", 2)[2]
                data = ">".join(head) + '>\n  <advance width="0"/>' + tail
            data = data.encode("utf-8")
            recorder.write(target / "glyphs" / filename, data)
        for name in old_order:
            data = old_glif(weight, name, old_contents[name], master)
            path = target / "glyphs" / old_contents[name]
            recorder.write(path, data if data is not None else (ufo(weight, PHASE6) / "glyphs" / old_contents[name]).read_bytes())
        recorder.write(target / "glyphs" / "contents.plist", plistlib.dumps(dict(sorted(contents.items()))))
        lib["public.glyphOrder"] = old_order + new_order
        lib[OPERATOR_KEY] = operator_boundaries(lib[OPERATOR_KEY])
        recorder.write(target / "lib.plist", plistlib.dumps(lib))
        recorder.write(target / "features.fea", features_text(master).encode("utf-8"))
        info = plistlib.loads((ufo(weight, PHASE6) / "fontinfo.plist").read_bytes())
        style = STYLE[weight]
        info.update(familyName=FAMILY, versionMinor=7, openTypeNameVersion=f"Version {VERSION} Experimental",
                    openTypeNameDescription="Sumi eMono 0.007 experimental Unicode expansion.",
                    openTypeNameUniqueID=f"{PS}-{style};{VERSION}", postscriptFullName=f"{FAMILY} {style}",
                    postscriptFontName=f"{PS}-{style}", openTypeOS2WinAscent=WIN_ASCENT)
        recorder.write(target / "fontinfo.plist", plistlib.dumps(info))
    recorder.save()
    if recorder.skipped:
        print("Hand-edited files kept (use --force to overwrite):", *recorder.skipped, sep="\n  ", file=sys.stderr)
    return recorder.differences if check else recorder.skipped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--initialize", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--check", action="store_true",
                        help="regenerate in memory and report files that differ; write nothing")
    args = parser.parse_args()
    if args.check:
        differences = check_sources()
        if differences:
            raise SystemExit("Sources differ from the generator:\n  " + "\n  ".join(differences))
        print(f"{len(REGISTRY)} glyphs: sources match the generator")
        return
    if args.initialize:
        initialize()
    masters = build_results()
    write_masters(masters, args.force)
    print(f"{len(REGISTRY)} glyphs generated in {SOURCE}")


def check_sources():
    """Files of sources/phase7 that the generator would write differently."""
    return write_masters(build_results(), check=True)


if __name__ == "__main__":
    main()
