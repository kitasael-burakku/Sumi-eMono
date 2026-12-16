"""features.fea of the 0.007 masters.

The historical compiler (scripts/build_font.py) still generates ``calt`` from
lib.plist and ``mark``/``mkmk`` for the ``top`` anchors. This module writes the
rest: ``ccmp`` and ``mark``/``mkmk`` for the anchor classes added in phase 7.
The contextual rules in ``ccmp`` mirror exactly what the precomposed glyphs
draw, so NFC and NFD give the same positions even without a precomposed glyph.
"""
from fontTools.misc.roundTools import otRound

from phase7.context import REGISTRY
from phase7.repertoire import chars

ANCHOR_CLASSES = ("bottom", "ogonek", "topright", "tonos")

# Characters that join the operator boundary class of the calt guard. They are
# operators or arrows introduced in phase 7: a ligature next to them is ignored,
# as it is next to the approved ASCII operators. Letters and box drawing stay out.
NEW_BOUNDARIES = chars("↑↓↔↕↖↗↘↙↜↝↤↦↩↪↵↺↻⇄⇆⇐⇑⇒⇓⇔⇕⇤⇥"
                       "∀∂∃∄∅∆∇∈∉∋∏∑∓∘√∛∜∝∞∠∥∧∨∩∪∫∬∮∴∵≡⊂⊃⊆⊇⊥⋅¬¦‹›")

COMMA_BASES = ("G", "K", "L", "N", "R", "k", "l", "n", "r")
CARON_BASES = ("d", "l", "t", "L")
# Spacing accents whose canonical decomposition is a spacing accent plus a
# combining mark (no base letter): composed back by ccmp (7K).
SPACING_COMPOSITIONS = ((("dieresis", "acutecomb"), "dieresistonos"),)
DOTTED = (("i", "i.dotless"), ("j", "j.dotless"), ("iogonek", "iogonek.dotless"))


def operator_boundaries(old):
    encoded = {cp for spec in REGISTRY.values() for cp in spec.unicodes}
    added = "".join(chr(cp) for cp in NEW_BOUNDARIES if chr(cp) not in old and cp in encoded)
    return old + added


def glyph_names(master):
    names = [n for n in REGISTRY]
    return names


def top_marks(master):
    marks = ["gravecomb", "acutecomb", "uni0302", "tildecomb", "uni0308"]
    marks += [name for name in REGISTRY if "_top" in master.anchors(name)]
    return marks


def greek(master, capital):
    from phase7.glyphs_greek import GREEK_BASES
    return [name for name in GREEK_BASES if name[0].isupper() == capital and name in REGISTRY]


def tonos_ligatures():
    from phase7.glyphs_greek import shifted_tonos_capitals
    rules = [f"    sub {base} tonos.case by {name};" for name, base in shifted_tonos_capitals()
             if name in REGISTRY and base in REGISTRY]
    for sequence, name in SPACING_COMPOSITIONS:
        if name in REGISTRY:
            rules.append(f"    sub {' '.join(sequence)} by {name};")
    return rules


def shifted_ligatures():
    """Latin precomposed glyphs moved as a whole in some master (7K.1: ď).

    The sequence is the one ccmp has already produced (d + caroncomb.alt), so
    the ligature comes after the contextual mark forms.
    """
    from phase7.glyphs_latin import COMPOSITE_SHIFT, decomposition
    rules = []
    for name in COMPOSITE_SHIFT:
        if name not in REGISTRY or not any(COMPOSITE_SHIFT[name]):
            continue
        (code,) = REGISTRY[name].unicodes
        base, marks = decomposition(code)
        rules.append(f"    sub {' '.join((base, *marks))} by {name};")
    return rules


OVERLAY = 0x0338
OVERLAY_ANCHOR = (300, 313)   # middle of the cell on the mathematical axis


def encoded():
    """Code point -> glyph name of every encoded glyph of 0.007."""
    from phase7.context import existing
    names = dict(existing())
    for spec in REGISTRY.values():
        for cp in spec.unicodes:
            names[cp] = spec.name
    return names


def overlay_compositions():
    """(base, precomposed) glyph pairs whose canonical decomposition is base + U+0338.

    Every such precomposed character of the repertoire has its own drawing
    (≠ approved in 0.006, ∉ ∄ in 7H), so ccmp composes the decomposed sequence
    into it instead of relying on HarfBuzz recomposition (7K.1).
    """
    import unicodedata
    names = encoded()
    if OVERLAY not in names:
        return []
    pairs = []
    for cp, name in sorted(names.items()):
        nfd = unicodedata.normalize("NFD", chr(cp))
        if len(nfd) == 2 and ord(nfd[1]) == OVERLAY and ord(nfd[0]) in names:
            pairs.append((names[ord(nfd[0])], name))
    return pairs


def overlay_bases(master):
    """Spacing glyphs that take U+0338: every 600-unit glyph except the calt pieces."""
    old = sorted(master._glyphs.keys())
    names = old + [n for n in REGISTRY if not master.is_old(n)]
    return [n for n in names if master.width(n) == 600 and n not in (".notdef", "operator.spacer")
            and not n.endswith(".liga")]


def anchor_text(point):
    x, y = point
    return f"<anchor {otRound(x)} {otRound(y)}>"


def mark_features(master):
    """One lookup per anchor class.

    Every base in a lookup must carry the anchors of every mark class in it,
    or FontForge reports a missing anchor (0x100000); one class per lookup
    keeps each base complete without inventing anchors.
    """
    old = [name for name in master._glyphs.keys()]
    names = sorted(set(old)) + [n for n in REGISTRY if not master.is_old(n)]
    classes, bases, stacks = [], [], []
    for anchor in ANCHOR_CLASSES:
        marks = [n for n in names if f"_{anchor}" in master.anchors(n)]
        if not marks:
            continue
        stack = []
        for name in marks:
            classes.append(f"markClass {name} {anchor_text(master.anchors(name)['_' + anchor])} @Marks_{anchor};")
            if anchor in master.anchors(name):
                stack.append(f"        pos mark {name} {anchor_text(master.anchors(name)[anchor])} mark @Marks_{anchor};")
        base = [f"        pos base {name} {anchor_text(master.anchors(name)[anchor])} mark @Marks_{anchor};"
                for name in names
                if anchor in master.anchors(name) and f"_{anchor}" not in master.anchors(name)]
        if base:
            bases += [f"    lookup Mark_{anchor} {{", *base, f"    }} Mark_{anchor};"]
        if stack:
            stacks += [f"    lookup MarkMark_{anchor} {{", *stack, f"    }} MarkMark_{anchor};"]
    overlay = [n for n in names if "_overlay" in master.anchors(n)]
    if overlay:
        # 7K.1: U+0338 on any spacing glyph, centred in the cell on the
        # mathematical axis. The mark is drawn in that position already, so
        # the attachment offset is zero after a 600-unit base.
        classes += [f"markClass {n} {anchor_text(master.anchors(n)['_overlay'])} @Marks_overlay;" for n in overlay]
        classes.append(f"@OverlayBases = [{' '.join(overlay_bases(master))}];")
        bases += ["    lookup Mark_overlay {",
                  f"        pos base @OverlayBases {anchor_text(OVERLAY_ANCHOR)} mark @Marks_overlay;",
                  "    } Mark_overlay;"]
    lines = ["", "# Mark classes added in phase 7 (top marks come from the compiler).", *classes,
             "feature mark {", *bases, "} mark;"]
    if stacks:
        lines += ["feature mkmk {", *stacks, "} mkmk;"]
    return lines


def features_text(master):
    above = " ".join(top_marks(master))
    dotted = " ".join(a for a, _ in DOTTED)
    dotless = " ".join(b for _, b in DOTTED)
    greek_lower = " ".join(greek(master, False))
    greek_upper = " ".join(greek(master, True))
    overlay = overlay_compositions()
    lines = [
        "languagesystem DFLT dflt;",
        "languagesystem latn dflt;",
        "languagesystem grek dflt;",
        "",
        "# Generated by scripts/phase7/extend.py. Do not edit by hand: change the",
        "# generator and rebuild. The compiler emits calt from com.sumiEmono.ligatures",
        "# in lib.plist and mark/mkmk for the top anchors.",
        "",
        f"@Dotted = [{dotted}];",
        f"@Dotless = [{dotless}];",
        f"@AboveMarks = [{above}];",
        "@BelowMarks = [uni0326 uni0327 uni0328];",
        f"@CommaBases = [{' '.join(COMMA_BASES)}];",
        f"@CaronBases = [{' '.join(CARON_BASES)}];",
        f"@GreekLower = [{greek_lower}];",
        f"@GreekUpper = [{greek_upper}];",
        "",
        "feature ccmp {",
        "    sub @Dotted' @AboveMarks by @Dotless;",
        "    # A mark below between the letter and the mark above (Lithuanian į̇).",
        "    sub @Dotted' @BelowMarks @AboveMarks by @Dotless;",
        "    # Latvian and Livonian letters draw the cedilla as a comma.",
        "    sub @CommaBases uni0327' by uni0326;",
        "    sub g uni0327' by uni0312;",
        "    # Slovak and Czech ď ľ ť Ľ use a vertical caron at the right.",
        "    sub @CaronBases uni030C' by caroncomb.alt;",
        "    # Greek tonos: steeper on small letters, at the left of capitals,",
        "    # and between the dots of the dialytika.",
        "    sub @GreekLower uni0308 acutecomb' by tonoscomb;",
        "    sub @GreekLower acutecomb' by tonoscomb;",
        "    sub @GreekUpper acutecomb' by tonos.case;",
        "} ccmp;",
        "",
        "feature ccmp {",
        "    sub uni0308 tonoscomb by uni0344;",
        "} ccmp;",
        "",
        "# Capitals with tonos whose precomposed glyph moves the base right (and",
        "# scales Omega) to make room for the tonos: GPOS mark can only move the mark,",
        "# so the decomposed sequence is composed into the same precomposed glyph.",
        "# U+0385 (spacing dialytika tonos) = U+00A8 U+0301 has no base to attach to.",
        "feature ccmp {",
        *tonos_ligatures(),
        "} ccmp;",
        "",
        "# 7K.1: d-caron is moved left as a whole in the heavy weights (Bold master",
        "# -45); the decomposed sequence is composed into the same glyph.",
        "feature ccmp {",
        *shifted_ligatures(),
        "} ccmp;",
        *(["",
           "# 7K.1: the precomposed negations draw their own slash; base + U+0338",
           "# is composed into them so that NFD draws the NFC outline.",
           "feature ccmp {",
           *(f"    sub {base} uni0338 by {name};" for base, name in overlay),
           "} ccmp;"] if overlay else []),
        *mark_features(master),
        "",
    ]
    return "\n".join(lines)
