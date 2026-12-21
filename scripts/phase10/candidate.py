"""10H · Ensambla la candidata experimental Sumi-eMono 0.010 para revisión.

Copia, sin tocar sus bytes, lo que ya compilaron y verificaron las demás
subfases a ``build/phase10/candidata/``:

* ``static/``: Light, Regular, Medium, SemiBold y Bold (``phase10.build``);
* ``variable/``: ``wght`` 300–700;
* ``nl/static`` y ``nl/variable``: edición sin ligaduras (``phase10.nl``);
* ``web/``: los doce WOFF2 (``phase10.web``);
* ``OFL.txt``, ``OFL-FAQ.txt`` y ``LEEME.md``;
* ``SHA256SUMS`` de todo lo anterior.

No incluye la variante Nerd (``build/phase10/nerd``, solo local) ni las
estáticas con ttfautohint (artefacto de evaluación de 10D, no adoptado).
La candidata no es una versión oficial: no se consolida en ``build/0.010``.
"""
from hashlib import sha256
import shutil

from build_font import ROOT
from phase10.common import OUTPUT, STYLES, font_path
from phase10.nl import nl_path
from phase10.web import WEB

CANDIDATE = OUTPUT / "candidata"

README = """# Sumi-eMono 0.010 Experimental · candidata

Candidata experimental para revisión humana. **No es una versión oficial**:
no se ha consolidado, instalado ni publicado. La versión oficial sigue siendo
Sumi-eMono 0.009 (`build/0.009/`).

- `static/`: cinco pesos (300, 400, 500, 600, 700).
- `variable/`: fuente variable `wght` 300–700.
- `nl/`: edición NL, sin ligaduras de programación (`calt`), con la misma
  composición Unicode (`ccmp`, `mark`, `mkmk`) y las mismas funciones
  opcionales (`zero`, `cv01`, `case`, `sups`, `subs`, `sinf`, `frac`).
- `web/`: WOFF2 de todo lo anterior.

Familias: «Sumi-eMono 010 Experimental» y «Sumi-eMono NL 010 Experimental»,
con nombres propios para que convivan con 0.009 durante la revisión.

Licencia: SIL Open Font License 1.1 con el nombre reservado «Sumi-eMono»
(`OFL.txt`). Diseño: Keiko. © 2026 kitasa-elburakku.

Cambios, pruebas, decisiones y limitaciones: `docs/FASE-10.md` del proyecto.
Integridad: `sha256sum -c SHA256SUMS` desde este directorio.
"""


def files():
    entries = [(font_path(style), f"static/{font_path(style).name}") for style in STYLES.values()]
    entries.append((font_path("Variable"), f"variable/{font_path('Variable').name}"))
    entries += [(nl_path(style), f"nl/static/{nl_path(style).name}") for style in STYLES.values()]
    entries.append((nl_path("Variable"), f"nl/variable/{nl_path('Variable').name}"))
    entries += [(path, f"web/{path.name}") for path in sorted(WEB.glob("*.woff2"))]
    entries += [(ROOT / "OFL.txt", "OFL.txt"), (ROOT / "OFL-FAQ.txt", "OFL-FAQ.txt")]
    return entries


def assemble(target=CANDIDATE):
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    entries = files()
    if sum(1 for _, name in entries if name.startswith("web/")) != 12:
        raise ValueError("Faltan WOFF2: ejecutar antes phase10.web")
    for source, name in entries:
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    (target / "LEEME.md").write_text(README, "utf-8")
    listing = sorted(p for p in target.rglob("*") if p.is_file() and p.name != "SHA256SUMS")
    sums = "".join(f"{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(target).as_posix()}\n" for p in listing)
    (target / "SHA256SUMS").write_text(sums)
    # Manifiesto de la compilación experimental (las seis TTF de build/phase10).
    builds = sorted(OUTPUT.glob("Sumi-eMono-*.ttf"))
    (OUTPUT / "SHA256SUMS").write_text("".join(f"{sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in builds))
    print(sums, end="")


def check(target=CANDIDATE):
    for line in (target / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if sha256((target / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{name}: SHA-256 distinto")
    for source, name in files():
        if source.read_bytes() != (target / name).read_bytes():
            raise SystemExit(f"{name}: no coincide con su compilación")
    print("candidata verificada")


if __name__ == "__main__":
    import sys
    check() if "--check" in sys.argv else assemble()
