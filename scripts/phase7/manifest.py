"""Phase 7 Unicode manifest and per-block coverage report.

The manifest lists every code point of every block that Sumi eMono touches
(the blocks of 0.006 and those of phase 7): implemented, approved in 0.006,
or excluded with a reason. Implemented rows carry the glyph, the advance
measured in the compiled fonts (identical in the five weights), the strategy
of the drawing, the behaviour along wght, the compatibility method of the
masters and the composition dependencies. Glyphs without a code point
(auxiliary components and alternates) are listed apart.

Outputs: build/phase7/manifest.csv, build/phase7/manifest.json and
docs/FASE-7-COBERTURA.md.
"""
import csv
import io
import json
import unicodedata
from collections import Counter, OrderedDict

from fontTools.ttLib import TTFont

from build_font import ROOT
from phase7 import repertoire
from phase7.build import OUTPUT, STYLES, font_path
from phase7.context import REGISTRY, existing
from phase7.extend import METHOD, FITTED, build_results

MANIFEST_CSV = OUTPUT / "manifest.csv"
MANIFEST_JSON = OUTPUT / "manifest.json"
COVERAGE = ROOT / "docs/FASE-7-COBERTURA.md"

FIELDS = ("codigo", "caracter", "nombre", "bloque", "categoria", "clase", "glifo", "avance", "estrategia",
          "wght", "compatibilidad", "estado", "subfase", "dependencias", "motivo")

# --- exclusion reasons --------------------------------------------------------

GREEK_RANGES = (
    ((0x0370, 0x0373), "letra arcaica (heta, sampi arcaica); fuera de la selección del griego moderno"),
    ((0x0374, 0x0375), "signo numérico griego; fuera de la selección"),
    ((0x0376, 0x0377), "digamma panfilia; letra arcaica"),
    ((0x037A, 0x037A), "ypogegrammeni (iota suscrita): ortografía politónica fuera de alcance"),
    ((0x037B, 0x037D), "sigma lunada invertida o con punto; uso editorial fuera de alcance"),
    ((0x037F, 0x037F), "yot; uso lingüístico especializado"),
    ((0x03CF, 0x03CF), "kai; símbolo especializado"),
    ((0x03D0, 0x03D0), "variante beta curva; solo se incluyen ϑ ϕ ϖ ϵ como variantes matemáticas"),
    ((0x03D2, 0x03D4), "variantes de upsilon con gancho; fuera de la selección"),
    ((0x03D7, 0x03D7), "kai; símbolo especializado"),
    ((0x03D8, 0x03E1), "letras arcaicas y numéricas (qoppa, stigma, digamma, koppa, sampi)"),
    ((0x03E2, 0x03EF), "letras coptas del bloque griego; otro sistema de escritura"),
    ((0x03F0, 0x03F4), "variantes matemáticas no seleccionadas (ϰ ϱ ϲ ϳ ϴ)"),
    ((0x03F6, 0x03FF), "variantes y letras especializadas (épsilon invertida, sho, san, sigmas lunadas)"),
)


# Code points that admit no glyph: they are not exclusions (7K distinguishes them
# in the manifest instead of calling everything without a glyph "excluido").
SEMANTIC_STATE = {"Cc": "sin glifo: control", "Cn": "sin glifo: reservado"}
# Classes of repertoire.kind, grouped for the block table.
CLASS_GROUPS = OrderedDict((("gráficos", ("imprimible", "marca")), ("espacios", ("espacio",)),
                            ("formato", ("formato",)), ("controles", ("control",)),
                            ("reservados", ("reservado",)), ("otros", ("uso privado", "sustituto"))))


def class_group(kind):
    return next(group for group, kinds in CLASS_GROUPS.items() if kind in kinds)


def exclusion_reason(codepoint):
    category = unicodedata.category(chr(codepoint))
    if category == "Cn":
        return f"reservado: sin asignar en Unicode {repertoire.UNICODE_VERSION}"
    if category == "Cc":
        return "control: sin representación visible por semántica; no recibe glifo"
    if category == "Cf":
        return "formato: invisible por semántica; queda fuera de alcance sin un tratamiento específico"
    if category in ("Zs", "Zl", "Zp"):
        return "espacio o separador de anchura especial; incompatible con la celda fija sin tratamiento propio"
    if category == "Co":
        return "uso privado: no se usa para simular cobertura estándar"
    for (first, last), reason in GREEK_RANGES:
        if first <= codepoint <= last:
            return reason
    block = repertoire.block_of(codepoint)
    return f"fuera de la selección de la fase 7 para {block}"


# --- rows -----------------------------------------------------------------------

def _measure():
    """Advance per glyph, checked identical across the five static faces."""
    advances = {}
    for style in STYLES.values():
        with TTFont(font_path(style)) as font:
            for name, (width, _) in font["hmtx"].metrics.items():
                if advances.setdefault(name, width) != width:
                    raise ValueError(f"{name}: advance differs in {style}")
    with TTFont(font_path("Regular")) as font:
        cmap = font.getBestCmap()
        components = {}
        glyf = font["glyf"]
        for name in font.getGlyphOrder():
            glyph = glyf[name]
            if glyph.isComposite():
                components[name] = [c.glyphName for c in glyph.components]
        order = font.getGlyphOrder()
    return advances, cmap, components, order


def touched_blocks(codepoints):
    names = OrderedDict()
    for codepoint in sorted(codepoints):
        names.setdefault(repertoire.block_of(codepoint), None)
    return list(names)


def rows():
    repertoire.check_unicode_version()
    build_results()  # fills METHOD and FITTED, and loads the registry
    advances, cmap, components, order = _measure()
    approved = existing()  # 0.006 code points
    by_glyph = {spec.name: spec for spec in REGISTRY.values()}
    blocks = touched_blocks(cmap)
    out = []
    for block in blocks:
        for codepoint in repertoire.block_range(block):
            char = chr(codepoint)
            category = unicodedata.category(char)
            name = unicodedata.name(char, "")
            if not name and category == "Cc":
                name = "<control>"
            row = OrderedDict((field, "") for field in FIELDS)
            row.update(codigo=f"U+{codepoint:04X}", nombre=name, bloque=block, categoria=category,
                       clase=repertoire.kind(codepoint))
            if category not in ("Cc", "Cn", "Cs", "Co") and category[0] != "Z" or codepoint == 0x00A0:
                row["caracter"] = char if category[0] != "M" else "◌" + char
            glyph = cmap.get(codepoint)
            if glyph is None:
                state = SEMANTIC_STATE.get(category, "excluido")
                row.update(estado=state, motivo=exclusion_reason(codepoint))
                out.append(row)
                continue
            row.update(glifo=glyph, avance=advances[glyph])
            if codepoint in approved:
                row.update(estado="aprobado 0.006", estrategia="aprobado en 0.006", wght="variable",
                           compatibilidad="aprobado")
                extra = by_glyph.get(glyph)
                if extra is not None and codepoint not in extra.unicodes:
                    pass
            elif glyph not in by_glyph:
                row.update(estado="nuevo", estrategia="glifo aprobado en 0.006 al que se asigna este código",
                           wght="variable", compatibilidad="aprobado",
                           subfase=_phase_of(codepoint))
            else:
                spec = by_glyph[glyph]
                alias = codepoint in repertoire.ALIASES
                row.update(estado="nuevo (alias canónico)" if alias else "nuevo", estrategia=spec.strategy,
                           wght=spec.wght, subfase=spec.group,
                           compatibilidad=_compatibility(glyph))
                if alias:
                    row["motivo"] = f"comparte glifo con U+{repertoire.ALIASES[codepoint]:04X} " \
                                    "(equivalencia canónica)"
            deps = list(components.get(glyph, []))
            spec = by_glyph.get(glyph)
            if spec is not None:
                deps += [d for d in spec.deps if d not in deps]
            row["dependencias"] = " ".join(deps)
            out.append(row)
    auxiliary = []
    for name in order:
        spec = by_glyph.get(name)
        if spec is None or spec.unicodes:
            continue
        if any(name == g for g in cmap.values()):
            continue
        auxiliary.append(OrderedDict(glifo=name, avance=advances[name], estrategia=spec.strategy, wght=spec.wght,
                                     compatibilidad=_compatibility(name), subfase=spec.group,
                                     dependencias=" ".join(components.get(name, []) +
                                                           [d for d in spec.deps]),
                                     nota=spec.note))
    return out, auxiliary, order


def _phase_of(codepoint):
    for phase, codes in repertoire.SELECTIVE.items():
        if codepoint in repertoire.chars(codes) if isinstance(codes, str) else codepoint in codes:
            return phase
    for phase, block in repertoire.COMPLETE_BLOCKS.items():
        if repertoire.block_of(codepoint) == block:
            return phase
    return ""


def _compatibility(glyph):
    method = METHOD.get(glyph)
    if method is None:
        return "compuesto"
    if glyph in FITTED:
        fitted = ", ".join(f"{STYLES[w]} ×{f}" for w, f in sorted(FITTED[glyph].items()))
        return f"{method}; ajustado a la celda ({fitted})"
    return method


# --- outputs -----------------------------------------------------------------------

def manifest_csv(table):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(table)
    return buffer.getvalue()


def summary(table, auxiliary, order):
    implemented = [r for r in table if r["glifo"]]
    new = [r for r in implemented if r["estado"].startswith("nuevo")]
    approved = [r for r in implemented if r["estado"] == "aprobado 0.006"]
    marks = [r for r in implemented if r["clase"] == "marca"]
    per_block = OrderedDict()
    per_class = OrderedDict()
    for r in table:
        group = class_group(r["clase"])
        classes = per_class.setdefault(r["bloque"], OrderedDict((g, [0, 0]) for g in CLASS_GROUPS))
        classes[group][0] += 1
        classes[group][1] += bool(r["glifo"])
        block = per_block.setdefault(r["bloque"], Counter())
        block["total"] += 1
        if r["categoria"] not in ("Cn",):
            block["asignados"] += 1
        if r["glifo"]:
            block["implementados"] += 1
        elif r["categoria"] in ("Cc", "Cn"):
            block["sin_glifo_por_semantica"] += 1
        else:
            block["excluidos"] += 1
    complete = [b for b, c in per_block.items() if c["excluidos"] == 0]
    partial = [b for b, c in per_block.items() if c["excluidos"] > 0]
    return OrderedDict(
        unicode=repertoire.UNICODE_VERSION,
        caracteres_totales=len(implemented),
        caracteres_aprobados_0006=len(approved),
        caracteres_nuevos=len(new),
        glifos_totales=len(order),
        marcas_combinantes=len(marks),
        glifos_auxiliares=len(auxiliary),
        bloques_completos=complete,
        bloques_parciales=partial,
        exclusiones=sum(c["excluidos"] for c in per_block.values()),
        sin_glifo_por_semantica=sum(c["sin_glifo_por_semantica"] for c in per_block.values()),
        por_bloque={b: dict(c) for b, c in per_block.items()},
        # [code points, with glyph] per class: graphic (letters, marks, numbers,
        # punctuation, symbols), spaces (Zs), format (Cf), controls (Cc), reserved (Cn).
        clases_por_bloque={b: {g: v for g, v in c.items() if v[0]} for b, c in per_class.items()},
    )


def _ranges(codes):
    """Compress sorted code point strings into U+XXXX–U+YYYY ranges."""
    values = sorted(int(c[2:], 16) for c in codes)
    spans, start, previous = [], None, None
    for v in values:
        if start is None:
            start = previous = v
        elif v == previous + 1:
            previous = v
        else:
            spans.append((start, previous))
            start = previous = v
    if start is not None:
        spans.append((start, previous))
    return ", ".join(f"U+{a:04X}" if a == b else f"U+{a:04X}–U+{b:04X}" for a, b in spans)


def coverage_markdown(table, auxiliary, info):
    lines = [
        "# Sumi eMono · fase 7 · cobertura por bloque",
        "",
        "Documento generado por `scripts/phase7/manifest.py` a partir de las fuentes compiladas en "
        "`build/phase7/` y de los datos Unicode fijados "
        f"({info['unicode']}). No se edita a mano. El manifiesto completo, con un registro por punto de "
        "código, está en `build/phase7/manifest.csv`.",
        "",
        "## Recuento",
        "",
        "| Concepto | Cantidad |",
        "| --- | ---: |",
        f"| Caracteres codificados | {info['caracteres_totales']} |",
        f"| Aprobados en 0.006 | {info['caracteres_aprobados_0006']} |",
        f"| Nuevos en 0.007 | {info['caracteres_nuevos']} |",
        f"| Glifos | {info['glifos_totales']} |",
        f"| Marcas combinantes codificadas | {info['marcas_combinantes']} |",
        f"| Glifos auxiliares sin código nuevos | {info['glifos_auxiliares']} |",
        f"| Bloques completos | {len(info['bloques_completos'])} |",
        f"| Bloques parciales | {len(info['bloques_parciales'])} |",
        f"| Exclusiones con motivo | {info['exclusiones']} |",
        f"| Sin glifo por semántica (controles, reservados) | {info['sin_glifo_por_semantica']} |",
        "",
        "Un bloque es **completo** cuando todo punto de código asignado que admite representación tiene glifo: "
        "los caracteres gráficos (letras, marcas, cifras, puntuación y símbolos), los espacios (Zs) y los "
        "caracteres de formato (Cf). Los controles (Cc) y los reservados (Cn) no admiten representación, no "
        "reciben glifo y no cuentan como falta; en el manifiesto su estado es «sin glifo: control» o "
        "«sin glifo: reservado», no «excluido». Un bloque **parcial** no se declara completo: sus exclusiones "
        "aparecen abajo con su motivo.",
        "",
        "## Clases en los bloques completos",
        "",
        "Puntos de código con glifo / puntos de código de cada clase.",
        "",
        "| Bloque | Gráficos | Espacios (Zs) | Formato (Cf) | Controles (Cc) | Reservados (Cn) |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
        *(f"| {b} | " + " | ".join(
            f"{info['clases_por_bloque'][b][g][1]} / {info['clases_por_bloque'][b][g][0]}"
            if g in info["clases_por_bloque"][b] else "—"
            for g in ("gráficos", "espacios", "formato", "controles", "reservados")) + " |"
          for b in info["bloques_completos"]),
        "",
        "Espacios y formato con glifo: U+0020 y U+00A0 son celdas de 600 sin tinta; U+00AD (guion condicional) "
        "es invisible y sin avance dentro de la línea y su glifo (el guion) solo aparece en un corte de línea. "
        "U+2800 (patrón Braille vacío) es un carácter gráfico (So) sin tinta.",
        "",
        "## Bloques",
        "",
        "| Bloque | Puntos | Asignados | Con glifo | Sin glifo por semántica | Excluidos | Estado |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for block, c in info["por_bloque"].items():
        state = "completo" if block in info["bloques_completos"] else "parcial"
        lines.append(f"| {block} | {c.get('total', 0)} | {c.get('asignados', 0)} | {c.get('implementados', 0)} | "
                     f"{c.get('sin_glifo_por_semantica', 0)} | {c.get('excluidos', 0)} | {state} |")
    lines += ["", "## Exclusiones por bloque", ""]
    for block in info["bloques_parciales"]:
        lines += [f"### {block}", ""]
        reasons = OrderedDict()
        for r in table:
            if r["bloque"] == block and not r["glifo"] and r["categoria"] not in ("Cc", "Cn"):
                reasons.setdefault(r["motivo"], []).append(r["codigo"])
        for reason, codes in reasons.items():
            lines.append(f"- {reason} ({len(codes)}): {_ranges(codes)}")
        lines.append("")
    lines += ["## Glifos auxiliares sin código", "",
              "| Glifo | Avance | Estrategia | wght | Compatibilidad | Nota |", "| --- | ---: | --- | --- | --- | --- |"]
    for a in auxiliary:
        lines.append(f"| `{a['glifo']}` | {a['avance']} | {a['estrategia']} | {a['wght']} | {a['compatibilidad']} | "
                     f"{a['nota']} |")
    lines.append("")
    return "\n".join(lines)


def generate():
    table, auxiliary, order = rows()
    info = summary(table, auxiliary, order)
    return table, auxiliary, info


def main():
    table, auxiliary, info = generate()
    MANIFEST_CSV.write_text(manifest_csv(table), encoding="utf-8")
    MANIFEST_JSON.write_text(json.dumps({"resumen": info, "auxiliares": auxiliary}, ensure_ascii=False, indent=2)
                             + "\n", encoding="utf-8")
    COVERAGE.write_text(coverage_markdown(table, auxiliary, info), encoding="utf-8")
    print(json.dumps({k: v for k, v in info.items() if k != "por_bloque"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
