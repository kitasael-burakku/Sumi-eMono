"""Phase 7 target repertoire, Unicode data and glyph naming.

Unicode data: names, categories and decompositions come from Python's
``unicodedata`` (UCD 16.0.0); block ranges come from the pinned
``sources/phase7/ucd/Blocks-16.0.0.txt``. Both versions are checked so the
manifest can never silently mix Unicode versions.
"""
from functools import cache
from hashlib import sha256
import unicodedata

from build_font import ROOT

UNICODE_VERSION = "16.0.0"
BLOCKS_FILE = ROOT / "sources/phase7/ucd/Blocks-16.0.0.txt"
BLOCKS_SHA256 = "f3907b395d410f1b97342292ca6bc83dd12eb4b205f2a0c48efdef99e517d7b0"


def check_unicode_version():
    if unicodedata.unidata_version != UNICODE_VERSION:
        raise RuntimeError(f"unicodedata {unicodedata.unidata_version} != pinned {UNICODE_VERSION}")
    if sha256(BLOCKS_FILE.read_bytes()).hexdigest() != BLOCKS_SHA256:
        raise RuntimeError("Blocks.txt differs from the pinned Unicode 16.0.0 file")


@cache
def blocks():
    check_unicode_version()
    ranges = []
    for line in BLOCKS_FILE.read_text("utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        span, name = (part.strip() for part in line.split(";"))
        start, end = (int(x, 16) for x in span.split(".."))
        ranges.append((start, end, name))
    return tuple(ranges)


def block_of(codepoint):
    for start, end, name in blocks():
        if start <= codepoint <= end:
            return name
    return "No_Block"


def block_range(name):
    for start, end, block in blocks():
        if block == name:
            return range(start, end + 1)
    raise KeyError(name)


def assigned(codepoint):
    return unicodedata.category(chr(codepoint)) != "Cn"


def kind(codepoint):
    """Coarse class used by the manifest (printable, mark, space, ...)."""
    category = unicodedata.category(chr(codepoint))
    return {
        "Mn": "marca", "Mc": "marca", "Me": "marca", "Zs": "espacio", "Cc": "control",
        "Cf": "formato", "Cn": "reservado", "Co": "uso privado", "Cs": "sustituto",
    }.get(category, "imprimible")


def chars(text):
    return tuple(ord(c) for c in text)


# --------------------------------------------------------------------------
# Target repertoire. Complete blocks are listed by range; the selective groups
# are explicit so that the manifest documents every inclusion.

COMPLETE_BLOCKS = {
    "7B": "Latin-1 Supplement",       # U+00A0..U+00FF (U+0080..U+009F are C1 controls)
    "7C": "Latin Extended-A",
    "7D": "Box Drawing",
    "7E": "Block Elements",
    "7F": "Braille Patterns",
}

SELECTIVE = {
    # Marks needed by Latin-1, Latin Extended-A and Greek, plus their spacing forms.
    "7C": {
        "Combining Diacritical Marks": chars("̧̨̦̄̆̇̊̋̌̒̈́"),
        "Spacing Modifier Letters": chars("ˆˇ˘˙˚˛˜˝"),
    },
    "7G": {
        "Greek and Coptic": (
            *range(0x0391, 0x03A2), *range(0x03A3, 0x03AA),   # capitals (U+03A2 is unassigned)
            *range(0x03B1, 0x03CA),                           # small letters incl. final sigma
            *chars("ΆΈΉΊΌΎΏΐΪΫάέήίΰϊϋόύώ"),                    # tonos and dialytika
            *chars("΄΅·;"),               # tonos, dialytika tonos, ano teleia, question mark
            *chars("ϑϕϖϵ"),                                   # mathematical variants
        ),
    },
    "7H": {
        "Mathematical Operators": chars("∀∂∃∄∅∆∇∈∉∋∏∑∓∘√∛∜∝∞∠∥∧∨∩∪∫∬∮∴∵≡⊂⊃⊆⊇⊥⋅"),
        "Miscellaneous Technical": chars("⌀"),
        "Superscripts and Subscripts": chars("⁰ⁱ⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿ₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜ"),
        "Phonetic Extensions": chars("ᵢᵣᵤᵥ"),
        "Currency Symbols": chars("€₩₹₺₽₿"),
        "Latin Extended-B": chars("ƒ"),
        "Letterlike Symbols": chars("\u2113\u2122"),
    },
    "7I": {
        "Arrows": chars("↑↓↔↕↖↗↘↙↜↝↤↦↩↪↵↺↻⇄⇆⇐⇑⇒⇓⇔⇕⇤⇥"),
        "General Punctuation": chars("–—‚„†‡•‰′″‹›⁄"),
        "Geometric Shapes": chars("■□▪▫▲△▶▸▼▽◀◂◆◇○◉●◦"),
        "Dingbats": chars("✓✔✗✘❮❯"),
        "Specials": chars("�"),
    },
    # 7K.1 (authorised by the author): the overlay of the NFD forms of ∄ ∉ ≠.
    "7K.1": {
        "Combining Diacritical Marks": chars("\u0338"),
    },
}

# Characters of the complete blocks that are deliberately not given a glyph.
EXCLUDED = {}

# Canonical singletons that share the glyph of their normalised form.
ALIASES = {0x037E: 0x003B, 0x0387: 0x00B7, 0x2126: 0x03A9, 0x212B: 0x00C5}

# Explanations used by the manifest for special characters.
NOTES = {
    0x00A0: "Espacio de no separación: celda de 600 sin tinta.",
    0x00AD: "Guion condicional (Cf, ignorable por defecto): el glifo del guion solo aparece si la aplicación lo muestra al cortar la línea.",
    0x2800: "Patrón Braille vacío: celda de 600 sin tinta.",
    0x0131: "Se asigna al glifo i.dotless existente.",
    0x00B5: "Signo micro: compone mu griega (equivalencia de compatibilidad, no canónica).",
    0x0149: "Carácter obsoleto pero asignado; se dibuja como apóstrofo y n.",
    0xFFFD: "Carácter de sustitución.",
}


def target_codepoints():
    """Ordered mapping codepoint -> subphase for the phase 7 repertoire."""
    result = {}
    for phase, block in COMPLETE_BLOCKS.items():
        for cp in block_range(block):
            category = unicodedata.category(chr(cp))
            if category in ("Cc", "Cn", "Cs", "Co") or cp in EXCLUDED:
                continue
            result.setdefault(cp, phase)
    for phase, groups in SELECTIVE.items():
        for group, codepoints in groups.items():
            for cp in codepoints:
                if block_of(cp) != group:
                    raise ValueError(f"U+{cp:04X} is not in {group}")
                if not assigned(cp):
                    raise ValueError(f"U+{cp:04X} is unassigned")
                result.setdefault(cp, phase)
    for cp in ALIASES:
        result.setdefault(cp, "7G" if cp < 0x2000 else "7H")
    return result


# --------------------------------------------------------------------------
# Glyph names. Existing 0.006 names are kept. New names are readable and
# stable: production-style names for letters and uniXXXX elsewhere.

GREEK_NAMES = {
    "ALPHA": "alpha", "BETA": "beta", "GAMMA": "gamma", "DELTA": "delta", "EPSILON": "epsilon",
    "ZETA": "zeta", "ETA": "eta", "THETA": "theta", "IOTA": "iota", "KAPPA": "kappa",
    "LAMDA": "lambda", "MU": "mu", "NU": "nu", "XI": "xi", "OMICRON": "omicron", "PI": "pi",
    "RHO": "rho", "SIGMA": "sigma", "TAU": "tau", "UPSILON": "upsilon", "PHI": "phi",
    "CHI": "chi", "PSI": "psi", "OMEGA": "omega",
}

SPECIAL_NAMES = {
    0x00A0: "nbspace", 0x00AD: "softhyphen", 0x00B5: "micro", 0x0131: "i.dotless",
    0x03C2: "sigmafinal", 0x0384: "tonos", 0x0385: "dieresistonos", 0x03D1: "theta.math",
    0x03D5: "phi.math", 0x03D6: "pi.math", 0x03F5: "epsilon.lunate",
    0x0110: "Dcroat", 0x0111: "dcroat", 0x2206: "increment", 0x2113: "lsquare", 0x2122: "trademark",
}


@cache
def agl():
    from fontTools.agl import UV2AGL
    return UV2AGL


def greek_name(codepoint):
    name = unicodedata.name(chr(codepoint))
    if not name.startswith("GREEK "):
        return None
    words = name.removeprefix("GREEK ").split()
    if words[:2] in (["CAPITAL", "LETTER"], ["SMALL", "LETTER"]) and len(words) >= 3:
        base = GREEK_NAMES.get(words[2])
        if base is None:
            return None
        if words[0] == "CAPITAL":
            base = base[0].upper() + base[1:]
        suffix = "".join({"WITH": "", "AND": "", "TONOS": "tonos", "DIALYTIKA": "dieresis"}.get(w, w.lower())
                         for w in words[3:])
        return base + suffix
    return None


def glyph_name(codepoint, existing):
    """Glyph name for a codepoint; ``existing`` maps 0.006 codepoints to names."""
    if codepoint in existing:
        return existing[codepoint]
    if codepoint in ALIASES:
        return glyph_name(ALIASES[codepoint], existing)
    if codepoint in SPECIAL_NAMES:
        return SPECIAL_NAMES[codepoint]
    greek = greek_name(codepoint)
    if greek:
        return greek
    if 0x2190 <= codepoint <= 0x2BFF or 0x2800 <= codepoint <= 0x28FF:
        return f"uni{codepoint:04X}"
    name = agl().get(codepoint)
    if name and name.isalpha() and not name.startswith(("SF", "H")):
        return name
    return f"uni{codepoint:04X}"
