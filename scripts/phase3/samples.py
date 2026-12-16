"""Phase 3 repertoire and shared specimen text."""
from unicodedata import combining, normalize

SPANISH = "ñÑáéíóúÁÉÍÓÚüÜ¿¡"
MARKS = "\u0300\u0301\u0302\u0303\u0308"
QUOTES = "‘’“”«»"
SYMBOLS = "−×÷±≠≤≥≈·…←→◌"
EXTENDED = SPANISH + MARKS + QUOTES + SYMBOLS
ACCENTED = SPANISH[:-2]
WORDS = ("¿Quién leyó el pingüino?", "¡ÁÉÍÓÚ Ñ Ü!   mañana", "acción   año   envío   útil")
OPERATORS = ("a~>ñ   x->ó   x >= 2   x != 0", "x ≤ y   n ≠ 0   9 ÷ 3 ≈ 3", "x × y   ± 2   a ← b → c")
PUNCTUATION = ('“Mañana” · «sí»…  ‘hoy’', r"""# + * ~ - ^ / \ @ : ; " '""")
MARK_SAMPLES = tuple("◌" + mark for mark in MARKS)
KITTY_ROWS = (
    WORDS[0], normalize("NFD", WORDS[0]), WORDS[1],
    " ".join(MARK_SAMPLES) + "  i\u0302 j\u0308",
    PUNCTUATION[0], OPERATORS[0], OPERATORS[1], OPERATORS[2],
)


def clusters(text):
    cells = []
    for char in text:
        if combining(char) and cells:
            cells[-1] += char
        else:
            cells.append(char)
    return tuple(cells)
