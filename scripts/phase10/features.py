"""``calt`` de la fase 10: ligaduras de operador con vecinos selectivos.

Hasta 0.009 una ligadura solo se aplicaba si el tramo entero de signos de
operador coincidía con la secuencia: cualquier signo pegado (``--->.``,
``!--->``, ``$--->``) la anulaba. La fase 10 conserva el mecanismo de celdas
(``operator.spacer`` y glifo final de avance 600) y cambia solo la condición
de contexto. Un vecino anula la ligadura si:

* pertenece a la propia secuencia (``->->``, ``====>``, ``--->>`` siguen
  separados, como en la fase 4), o
* forma, con el signo del extremo, un par que aparece en alguna secuencia del
  corpus (catálogo de la fase 4 y ligaduras compiladas). Así ``!--->`` sigue
  separado por ``<!--`` y ``<=>`` por ``<=``; o
* es uno de los signos de :data:`ALWAYS`, que en lenguajes reales forman
  operadores con flechas (``->*`` en C++, ``@->``, ``/->``), o
* es una marca combinante (como en 0.009).

Solo la puntuación neutra (``. , : ; ? $ ( ) " '``) deja de anularla.

Como la búsqueda avanza de izquierda a derecha, el vecino izquierdo puede ser
ya el glifo final de una ligadura anterior: la clase izquierda incluye esos
glifos cuando su último signo está bloqueado.
"""
from phase4.catalog import CATALOGUE

ALWAYS = frozenset("*&+/%^\\@#")


def blocked(sequence, boundaries, corpus):
    """Signos que no pueden ir pegados a la izquierda y a la derecha."""
    pairs = {s[i:i + 2] for s in corpus for i in range(len(s) - 1)}
    own = set(sequence)
    left = {c for c in boundaries if c in own or c in ALWAYS or c + sequence[0] in pairs}
    right = {c for c in boundaries if c in own or c in ALWAYS or sequence[-1] + c in pairs}
    return left, right


def operator_features(sequences, boundaries, cmap, order, widths):
    """Sustituto de ``build_font.operator_features`` con la regla de la fase 10."""
    corpus = set(CATALOGUE) | set(sequences)
    mark_names = sorted(name for name in set(cmap.values()) if widths[name] == 0)
    ordered = sorted(sequences.items(), key=lambda pair: (-len(pair[0]), pair[0]))
    for sequence, target in ordered:
        if (len(sequence) < 2 or not set(sequence) <= set(boundaries) or target not in order
                or widths[target] != widths["operator.spacer"] or target in cmap.values()):
            raise ValueError(f"Ligadura de operador no válida: {sequence!r} -> {target}")

    declarations = ["lookup EmptyCell { sub [" + " ".join(cmap[ord(c)] for c in boundaries)
                    + "] by operator.spacer; } EmptyCell;"]
    rules = ["feature calt {"]
    for index, (sequence, target) in enumerate(ordered):
        names = [cmap[ord(c)] for c in sequence]
        left, right = blocked(sequence, boundaries, corpus)
        left_glyphs = sorted({cmap[ord(c)] for c in left}
                             | {glyph for seq, glyph in sequences.items() if seq[-1] in left})
        right_glyphs = sorted({cmap[ord(c)] for c in right} | set(mark_names))
        lookup = f"DrawOperator{index}"
        declarations.append(f"lookup {lookup} {{ sub {names[-1]} by {target}; }} {lookup};")
        marked = " ".join(f"{name}'" for name in names)
        if left_glyphs:
            declarations.append(f"@Left{index} = [{' '.join(left_glyphs)}];")
            rules.append(f"ignore sub @Left{index} {marked};")
        if right_glyphs:
            declarations.append(f"@Right{index} = [{' '.join(right_glyphs)}];")
            rules.append(f"ignore sub {marked} @Right{index};")
        spacers = " ".join(f"{name}' lookup EmptyCell" for name in names[:-1])
        rules.append(f"sub {spacers} {names[-1]}' lookup {lookup};")
    return "\n".join(("", *declarations, *rules, "} calt;"))


# ---------------------------------------------------------------------------
# features.fea de la fase 10: el de 0.007 más las funciones nuevas.

SUPERIOR = {
    "zero": "uni2070", "zero.dotted": "uni2070", "one": "onesuperior", "two": "twosuperior",
    "three": "threesuperior", "four": "uni2074", "five": "uni2075", "six": "uni2076", "seven": "uni2077",
    "eight": "uni2078", "nine": "uni2079", "plus": "uni207A", "minus": "uni207B", "hyphen": "uni207B",
    "equal": "uni207C", "parenleft": "uni207D", "parenright": "uni207E", "i": "uni2071", "n": "uni207F",
}
INFERIOR = {
    "zero": "uni2080", "zero.dotted": "uni2080", "one": "uni2081", "two": "uni2082", "three": "uni2083",
    "four": "uni2084", "five": "uni2085", "six": "uni2086", "seven": "uni2087", "eight": "uni2088",
    "nine": "uni2089", "plus": "uni208A", "minus": "uni208B", "hyphen": "uni208B", "equal": "uni208C",
    "parenleft": "uni208D", "parenright": "uni208E", "a": "uni2090", "e": "uni2091", "o": "uni2092",
    "x": "uni2093", "h": "uni2095", "k": "uni2096", "l": "uni2097", "m": "uni2098", "n": "uni2099",
    "p": "uni209A", "s": "uni209B", "t": "uni209C", "i": "uni1D62", "r": "uni1D63", "u": "uni1D64",
    "v": "uni1D65",
}
DIGITS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "zero.dotted")


def overlay_names(text, removed, added):
    """Quita los glifos eliminados de las clases de 0.007 y añade los nuevos a
    ``@OverlayBases`` (posición de U+0338 sobre cualquier base)."""
    lines = []
    for line in text.splitlines():
        if line.startswith("@") and "[" in line:
            head, body = line.split("[", 1)
            names = body.rstrip("];").split()
            names = [n for n in names if n not in removed]
            if head.startswith("@OverlayBases"):
                names += [n for n in added if n not in names]
            line = f"{head}[{' '.join(names)}];"
        lines.append(line)
    out = "\n".join(lines) + "\n"
    for name in removed:
        if any(name in line.split() or f"{name};" in line or f"{name}'" in line for line in lines
               if not line.startswith("#")):
            raise ValueError(f"{name} sigue referenciado en features.fea")
    return out


def _mapping(table):
    sources = " ".join(table)
    targets = " ".join(table.values())
    return f"sub [{sources}] by [{targets}];"


def extra_features():
    num = " ".join(SUPERIOR[d] for d in DIGITS)
    den = " ".join(INFERIOR[d] for d in DIGITS)
    num_set = " ".join(dict.fromkeys(SUPERIOR[d] for d in DIGITS))
    den_set = " ".join(dict.fromkeys(INFERIOR[d] for d in DIGITS))
    digits = " ".join(DIGITS)
    return f"""
# ---------------------------------------------------------------------------
# Fase 10 (generado por scripts/phase10/extend.py).

# Z2: cero con punto, opcional. «zero» y la variante de carácter cv01.
feature zero {{
    sub zero by zero.dotted;
}} zero;

feature cv01 {{
    cvParameters {{
        FeatUILabelNameID {{
            name 3 1 0x0409 "Zero with dot";
            name 3 1 0x0C0A "Cero con punto";
        }};
    }};
    sub zero by zero.dotted;
}} cv01;

# ¡ y ¿ apoyados en la línea base dentro de texto en mayúsculas.
feature case {{
    sub exclamdown by exclamdown.case;
    sub questiondown by questiondown.case;
}} case;

# Superíndices e subíndices con los glifos de 0.007 (avance 600).
feature sups {{
    {_mapping(SUPERIOR)}
}} sups;

feature subs {{
    {_mapping(INFERIOR)}
}} subs;

feature sinf {{
    {_mapping(INFERIOR)}
}} sinf;

# Fracciones: 1/2 -> numerador volado, barra de fracción, denominador bajo.
@FracDigits = [{digits}];
@FracNum = [{num}];
@FracDen = [{den}];

lookup FracBar {{
    sub @FracDigits slash' @FracDigits by fraction;
}} FracBar;

lookup FracNumerator {{
    rsub @FracDigits' [fraction {num_set}] by @FracNum;
}} FracNumerator;

lookup FracDenominator {{
    sub [fraction {den_set}] @FracDigits' by @FracDen;
}} FracDenominator;

feature frac {{
    lookup FracBar;
    lookup FracNumerator;
    lookup FracDenominator;
}} frac;
"""
