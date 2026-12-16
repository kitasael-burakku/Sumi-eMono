"""The review inventory. The UFO lib owns the compiled substitutions."""
import plistlib
import re

from build_font import LIGATURE_KEY, MASTER, OPERATOR_KEY
from phase3.samples import MARKS

FAMILIES = {
    "Onduladas": "~> <~ <~> ~~> <~~ <~~> ~>> <<~ ~~>> <<~~".split(),
    "Rectas y compuestas": "-> <- --> <-- ---> <--- <-> <--> => ==> ===> <== <=== <=> <==> |-> <-| |=> <=|".split(),
    "Comparaciones": ">= <= == != === !== <>".split(),
    "Lógica y bits": "&& || !! << >> <<< >>> <<= >>= &= |= ^=".split(),
    "Aritmética y asignación": "++ -- ** += -= *= /= %= **= :=".split(),
    "Funcionales": "|> <| ||> <|| >>= =<< <*> <$> <+> <|>".split(),
    "Especiales": "=~ !~ ~= ?? ??= ?. ?: ?! !?".split(),
    "Comentarios y marcado": "// /// ///* /* /** */ **/ <!-- --> </ /> </>".split(),
    "Puntuación y delimitadores": ".. ... ..= ..< :: ::: := :> <: #[ #! [| |] {| |} () {}".split(),
}
# The committed catalogue covers the request. Omitted substitutions retain their input.
PRESERVE = {
    "Comparaciones": "Mantiene la cantidad de signos o el perfil de delimitadores angulares.",
    "Lógica y bits": "Mantiene los signos y su cantidad en desplazamientos, negaciones y asignaciones.",
    "Aritmética y asignación": "Mantiene el operador y el signo de asignación diferenciados.",
    "Funcionales": "Mantiene los delimitadores y el operador central o los signos de desplazamiento.",
    "Especiales": "Mantiene la puntuación reconocible en expresiones regulares y sintaxis condicional.",
    "Comentarios y marcado": "Mantiene la apertura, el cierre o la cantidad de barras y asteriscos.",
    "Puntuación y delimitadores": "Mantiene los límites de rango, la puntuación o los delimitadores originales.",
}
APPROVED = frozenset(("~>", "->", ">=", "!="))
CATALOGUE = tuple(dict.fromkeys(token for family in FAMILIES.values() for token in family))
CONFLICT_LINES = (
    "~> ~>> ~~> <~~>    ~>>>> <~~~> ~>->",
    "-> --> ---> |->    ->> ----> |->>",
    "!= !==   == === ==>    !=== ==== >=>=",
    "< <= <== <=>    >> >>= >>> >=-",
    ". .. ... ..=    ? ?? ??=    .... ??.",
    "a<~~>b  1===>2  ñ~>>ú  i\u0302-->n\u0303",
    "x->y->z   x->->z    x~>→y",
    "// a->b  /* x */   <!-- x -->",
    "a =~ /a->b/    ??= ?.    () {} #!",
)

def terminal_rows(version):
    return (
        "WM        ~> Hyprland",
        "Terminal  ~>> kitty",
        f"Fuente    ~~> Sumi eMono {version}",
        "Fastfetch    SO ~> CachyOS    Kernel ~~>> Linux",
        "Starship     ~/src ==> main   0 <- estado",
        "n\u0303<~~>u\u0308    1===>2    src |-> dst",
        "a~>b  a<~~>b  a~~>>b  a<==>b",
        "a -> b → c   x <= y ≤ z   ... …",
    )


TERMINAL = terminal_rows("0.005")
CODE = {
    "Rust": ("fn paso(x: i32) -> i32 {", "    if x >= 2 && x != 9 { x } else { 0 }", "}"),
    "Go": ("func paso(x int) int {", "    n := x << 2", "    return n", "}"),
    "C": ("int paso(int x) {", "    return x <= 2 ? x : 0;", "}"),
    "C++": ("auto f = [](int x) -> int {", "    return x >>= 2;", "};"),
    "Python": ("def paso(x: int) -> int:", "    return x ** 2 if x != 0 else ..."),
    "QML": ("import QtQuick", "Item {", "    property int valor: 3", "    property bool listo: valor >= 2", "}"),
    "Fish": ("function paso", "    echo ~/src '~~>' main", "end"),
    "Haskell": ("infixl 1 |>", "x |> f = f x", "paso :: Int -> Int", "paso x = x + 1", "dato = 3 |> paso"),
    "JavaScript": ("const f = (x) => x?.n ?? 0;", "if (a !== b) f(a);"),
    "TypeScript": ("const f = (n: number): number => n;", "let r = dato?.x ?? 0;"),
}


def ligatures():
    lib = plistlib.loads((MASTER / "lib.plist").read_bytes())
    return lib[LIGATURE_KEY], lib[OPERATOR_KEY]


def runs(boundaries):
    return re.compile("[" + re.escape(boundaries) + "]+")


def matched_spans(text, mapping, pattern):
    return [(found.start(), found.group()) for found in pattern.finditer(text)
            if found.group() in mapping and text[found.end():found.end() + 1] not in tuple(MARKS)]


def status(token, mapping):
    if token in APPROVED:
        return "aprobada"
    if token in mapping:
        return "experimental"
    return "separada"


def rationale(token, mapping):
    if token == "-->":
        return "Dos tramos visibles mantienen la cuenta de guiones en el cierre HTML."
    if token in mapping:
        return "Coincidencia del tramo completo."
    return next(PRESERVE[family] for family, members in FAMILIES.items()
                if token in members and family in PRESERVE)
