# Copyright (c) 2026 kitasa-elburakku
# SPDX-License-Identifier: MIT
"""Cierre de la fase 10: Sumi-eMono 0.010 oficial a partir de la candidata aprobada.

La autora aprobó visualmente la candidata experimental (Kitty y Neovim,
2026-12-21). Su manifiesto ``build/phase10/candidata/SHA256SUMS`` queda fijado
aquí (:data:`APPROVED_MANIFEST_SHA256`; copia en
``build/phase10/cierre/candidata-aprobada.SHA256SUMS``) y la versión oficial
se obtiene como en las fases 6, 7 y 9:

* de cada una de las doce TTF aprobadas (5 estáticas + variable, normal y NL)
  solo se reescribe la tabla ``name``: familia «Sumi-eMono» / «Sumi-eMono NL»,
  nombres PostScript ``Sumi-eMono-*`` / ``Sumi-eMonoNL-*`` (los de 0.009 para
  la familia normal), versión «0.010», la descripción, y los registros de
  licencia y autoría aprobados en 9K (0, 9, 13, 14). Los registros de la
  variable para las instancias con nombre llevan ``…-Variable-<estilo>`` como
  en 0.009;
* ``head.fontRevision`` ya es 0.010 en la candidata; en ``head`` solo cambia
  ``checkSumAdjustment``. Todas las demás tablas quedan byte a byte;
* los doce WOFF2 se generan desde esas TTF oficiales (sin pérdida; Brotli es
  determinista).

Salida: ``build/0.010/{static,variable,nl/static,nl/variable,web}/`` y
``build/0.010/SHA256SUMS`` (rutas relativas a la raíz, como 0.009), más el
informe tabla a tabla ``build/phase10/cierre/tablas.json``. Nunca sobrescribe
bytes distintos en ``build/0.010`` y no escribe en ninguna otra versión.

    PYTHONPATH=scripts python -m phase10.release            # consolidar
    PYTHONPATH=scripts python -m phase10.release --check    # recompilar en temporal y comparar
"""
import argparse
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from fontTools.ttLib import TTFont

from build_font import ROOT
from phase9k.common import COPYRIGHT, DESIGNER, LICENSE_URL
from phase9k.licenses import ofl_body
from phase10.common import STYLES

VERSION = "0.010"
CANDIDATE = ROOT / "build/phase10/candidata"
APPROVED_MANIFEST_SHA256 = "feaae42a0145644fe535642ca0254a595a0c96ee8c8a6d214096dd2a86f150cf"
OFFICIAL = ROOT / "build/0.010"
RECORDS = ROOT / "build/phase10/cierre"
STYLES_AND_VARIABLE = (*STYLES.values(), "Variable")
PLATFORMS = ((3, 1, 0x409), (1, 0, 0))
HEAD_FIELDS = (slice(0, 8), slice(12, None))  # todo salvo checkSumAdjustment (8:12)
FORBIDDEN_WORDS = ("Experimental", "010Exp", "010 Exp", "candidata")


@dataclass(frozen=True)
class Edition:
    key: str
    family: str
    ps: str
    description: str
    candidate_dir: str   # dentro de la candidata
    candidate_prefix: str
    official_dir: str    # dentro de build/0.010

    def candidate(self, style, root=CANDIDATE):
        kind = "variable" if style == "Variable" else "static"
        return root / self.candidate_dir / kind / f"{self.candidate_prefix}-{style}.ttf"

    def official(self, style, root=OFFICIAL):
        kind = "variable" if style == "Variable" else "static"
        return root / self.official_dir / kind / f"{self.ps}-{style}.ttf"

    def woff2(self, style, root=OFFICIAL):
        return root / "web" / f"{self.ps}-{style}.woff2"


EDITIONS = (
    Edition("normal", "Sumi-eMono", "Sumi-eMono", "Sumi-eMono upright monospaced typeface.",
            ".", "Sumi-eMono", "."),
    Edition("nl", "Sumi-eMono NL", "Sumi-eMonoNL",
            "Sumi-eMono NL upright monospaced typeface, without programming ligatures.",
            "nl", "Sumi-eMono-NL", "nl"),
)


def approved_digests():
    manifest = (CANDIDATE / "SHA256SUMS").read_bytes()
    if sha256(manifest).hexdigest() != APPROVED_MANIFEST_SHA256:
        raise ValueError("build/phase10/candidata/SHA256SUMS no es el manifiesto aprobado por la autora")
    return {CANDIDATE / name: digest for digest, name in
            (line.split("  ", 1) for line in manifest.decode().splitlines())}


def approved_bytes(path, digests):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digests[path]:
        raise ValueError(f"{path.relative_to(ROOT)} no coincide con la candidata aprobada")
    return data


def names(edition, style):
    variable = style == "Variable"
    typographic = "Regular" if variable else style
    legacy = edition.family if typographic in ("Regular", "Bold") else f"{edition.family} {style}"
    ps = f"{edition.ps}-{style}"
    return {
        0: COPYRIGHT, 1: legacy, 2: "Bold" if style == "Bold" else "Regular", 3: f"{ps};{VERSION}",
        4: f"{edition.family} {style}", 5: f"Version {VERSION}", 6: ps, 9: DESIGNER, 10: edition.description,
        13: ofl_body().strip("\n"), 14: LICENSE_URL, 16: edition.family, 17: typographic,
        **({25: f"{edition.ps}-Variable"} if variable else {}),
    }


def apply(font, edition, style):
    table = font["name"]
    for name_id, text in names(edition, style).items():
        for platform in PLATFORMS:
            table.setName(text, name_id, *platform)
    if style == "Variable":
        by_weight = {}
        for instance in font["fvar"].instances:
            by_weight[instance.postscriptNameID] = f"{edition.ps}-Variable-{STYLES[instance.coordinates['wght']]}"
        for record in table.names:
            if record.nameID in by_weight:
                record.string = by_weight[record.nameID]
    if round(font["head"].fontRevision, 3) != float(VERSION):
        raise ValueError(f"{style}: head.fontRevision {font['head'].fontRevision}")
    if font["OS/2"].fsType != 0:
        raise ValueError(f"{style}: fsType {font['OS/2'].fsType}")
    left = [r.toUnicode() for r in table.names if any(w in r.toUnicode() for w in FORBIDDEN_WORDS)]
    if left:
        raise ValueError(f"{style}: quedan nombres experimentales: {left}")


def records(font):
    return {f"{r.nameID}/{r.platformID}/{r.langID}": r.toUnicode() for r in font["name"].names}


def compare(before, after, label):
    """Informe tabla a tabla; falla si cambia algo fuera de name y head.checkSumAdjustment."""
    tables = {}
    if set(before.reader.keys()) != set(after.reader.keys()):
        raise ValueError(f"{label}: el conjunto de tablas cambió")
    for tag in sorted(before.reader.keys()):
        old, new = before.reader[tag], after.reader[tag]
        if tag == "head":
            if not all(old[s] == new[s] for s in HEAD_FIELDS):
                raise ValueError(f"{label}: head cambió fuera de checkSumAdjustment")
            tables[tag] = {"estado": "cambia" if old != new else "idéntica", "campos": ["checkSumAdjustment"]}
        elif tag == "name":
            tables[tag] = {"estado": "cambia", "bytes": [len(old), len(new)]}
        elif old != new:
            raise ValueError(f"{label}: la tabla {tag} cambió")
        else:
            tables[tag] = {"estado": "idéntica"}
    old_names, new_names = records(before), records(after)
    tables["name"]["registros"] = {
        key: {"candidata": old_names.get(key), "0.010": new_names.get(key) if not key.startswith("13/")
              else f"<texto OFL completo, {len(new_names[key])} caracteres>"}
        for key in sorted(set(old_names) | set(new_names), key=lambda k: tuple(map(int, k.split("/"))))
        if old_names.get(key) != new_names.get(key)}
    return tables


def official_files(root=OFFICIAL):
    paths = []
    for edition in EDITIONS:
        paths += [edition.official(s, root) for s in STYLES_AND_VARIABLE]
        paths += [edition.woff2(s, root) for s in STYLES_AND_VARIABLE]
    return sorted(paths)


def build(output):
    """Escribe las 12 TTF y los 12 WOFF2 en ``output``; devuelve el informe."""
    digests = approved_digests()
    report = {}
    for edition in EDITIONS:
        for style in STYLES_AND_VARIABLE:
            source = edition.candidate(style)
            data = approved_bytes(source, digests)
            with TTFont(BytesIO(data), checkChecksums=2, recalcTimestamp=False, recalcBBoxes=False) as font:
                apply(font, edition, style)
                stream = BytesIO()
                font.save(stream)
            target = edition.official(style, output)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(stream.getvalue())
            with TTFont(BytesIO(data)) as before, TTFont(target, checkChecksums=2) as after:
                report[target.relative_to(output).as_posix()] = compare(before, after, target.name)
            with TTFont(target, recalcTimestamp=False) as font:
                font.flavor = "woff2"
                web = edition.woff2(style, output)
                web.parent.mkdir(parents=True, exist_ok=True)
                font.save(web, reorderTables=False)
    return report


def manifest(root=OFFICIAL):
    """Líneas de SHA256SUMS con rutas relativas a la raíz del proyecto (build/0.010/...)."""
    return "".join(f"{sha256(p.read_bytes()).hexdigest()}  build/0.010/{p.relative_to(root).as_posix()}\n"
                   for p in official_files(root))


def consolidate():
    with TemporaryDirectory(prefix="sumi010-") as temporary:
        staged = Path(temporary)
        report = build(staged)
        sums = manifest(staged)
        for path in official_files(staged):
            target = OFFICIAL / path.relative_to(staged)
            if target.exists() and target.read_bytes() != path.read_bytes():
                raise SystemExit(f"{target.relative_to(ROOT)} ya existe con otros bytes: no se sobrescribe")
        existing = OFFICIAL / "SHA256SUMS"
        if existing.exists() and existing.read_text() != sums:
            raise SystemExit("build/0.010/SHA256SUMS ya existe con otro contenido: no se sobrescribe")
        for path in official_files(staged):
            target = OFFICIAL / path.relative_to(staged)
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                target.write_bytes(path.read_bytes())
        existing.write_text(sums)
    RECORDS.mkdir(parents=True, exist_ok=True)
    (RECORDS / "tablas.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(sums, end="")


def check():
    """Recompila desde la candidata aprobada en un temporal: mismos bytes que build/0.010."""
    with TemporaryDirectory(prefix="sumi010-check-") as temporary:
        staged = Path(temporary)
        build(staged)
        sums = manifest(staged)
        if (OFFICIAL / "SHA256SUMS").read_text() != sums:
            raise SystemExit("build/0.010/SHA256SUMS no coincide con la recompilación")
        for path in official_files(staged):
            if path.read_bytes() != (OFFICIAL / path.relative_to(staged)).read_bytes():
                raise SystemExit(f"{path.relative_to(staged)} no se reproduce")
    files = sorted(p for p in OFFICIAL.rglob("*") if p.is_file())
    if files != sorted([*official_files(), OFFICIAL / "SHA256SUMS"]):
        raise SystemExit("build/0.010 contiene archivos inesperados")
    print(f"build/0.010: {len(files) - 1} archivos idénticos a la recompilación desde la candidata aprobada")
    return len(files) - 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check() if parser.parse_args().check else consolidate()
