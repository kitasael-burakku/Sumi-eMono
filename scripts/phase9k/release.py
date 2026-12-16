"""9K: the Sumi-eMono 0.009 local candidate, from the official 0.007 faces.

The six official 0.007 TTFs (build/0.007, checked against their manifest,
whose own digest is pinned) are copied with:

* the name table rewritten: family Sumi-eMono (IDs 1, 4, 16), unique ID and
  version 0.009 (IDs 3, 5), description (ID 10), and the new records 0
  (copyright and Reserved Font Name), 9 (designer), 13 (the OFL text) and
  14 (licence URL), on the same two platforms as the existing records. The
  PostScript names (ID 6, 25 and the named instances) do not change, nor do
  the fvar/STAT records (Weight, Light...), which carry no family name;
* head.fontRevision = 0.009 (590/65536), consistent with ID 5.

Every other table must stay byte for byte; in head only fontRevision and
checkSumAdjustment may differ. fsType must stay 0 (installable embedding),
which agrees with the OFL. Nothing in build/0.007 is written.

Output: build/phase9k/0.009/{static,variable}/, its SHA256SUMS and
build/phase9k/tablas.json (the table-by-table report).

    PYTHONPATH=scripts python -m phase9k.release [--output DIR]
"""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from fontTools.ttLib import TTFont

from build_font import ROOT
from phase7.build import STYLES
from phase9k.common import (COPYRIGHT, DESIGNER, FAMILY, LICENSE_URL, OUT, PS, RELEASE, SOURCE,
                            SOURCE_MANIFEST_SHA256, VARIABLE_PS, VERSION)
from phase9k.licenses import ofl_body

STYLES_AND_VARIABLE = (*STYLES.values(), "Variable")
PLATFORMS = ((3, 1, 0x409), (1, 0, 0))
HEAD_FIELDS = (slice(0, 4), slice(12, None))  # everything but fontRevision (4:8) and checkSumAdjustment (8:12)


def face_path(style, root=RELEASE):
    return root / ("variable" if style == "Variable" else "static") / f"{PS}-{style}.ttf"


def source_digests():
    manifest = (SOURCE / "SHA256SUMS").read_bytes()
    if sha256(manifest).hexdigest() != SOURCE_MANIFEST_SHA256:
        raise ValueError("build/0.007/SHA256SUMS no es el manifiesto oficial cerrado")
    return {ROOT / name: digest for digest, name in
            (line.split("  ", 1) for line in manifest.decode().splitlines())}


def source_bytes(style, digests):
    path = face_path(style, SOURCE)
    data = path.read_bytes()
    if sha256(data).hexdigest() != digests[path]:
        raise ValueError(f"{path} no es el TTF oficial de 0.007")
    return data


def licence_text():
    """Name ID 13: the OFL statement and full licence text (OFL-FAQ 4.2.2)."""
    return ofl_body().strip("\n")


def candidate_names(style):
    variable = style == "Variable"
    typographic = "Regular" if variable else style
    legacy_family = FAMILY if typographic in ("Regular", "Bold") else f"{FAMILY} {style}"
    ps = f"{PS}-{style}"
    return {
        0: COPYRIGHT,
        1: legacy_family,
        2: "Bold" if style == "Bold" else "Regular",
        3: f"{ps};{VERSION}",
        4: f"{FAMILY} {style}",
        5: f"Version {VERSION}",
        6: ps,
        9: DESIGNER,
        10: f"{FAMILY} upright monospaced typeface.",
        13: licence_text(),
        14: LICENSE_URL,
        16: FAMILY,
        17: typographic,
        **({25: VARIABLE_PS} if variable else {}),
    }


def apply(font, style):
    name = font["name"]
    for name_id, text in candidate_names(style).items():
        for platform in PLATFORMS:
            name.setName(text, name_id, *platform)
    font["head"].fontRevision = float(VERSION)
    if font["OS/2"].fsType != 0:
        raise ValueError(f"{style}: fsType {font['OS/2'].fsType} restringe la incrustación")


def records(font):
    return {f"{r.nameID}/{r.platformID}": r.toUnicode() for r in font["name"].names}


def compare(before, after, style):
    """Table-by-table comparison; raises if anything but name/head changed."""
    tables = {}
    if set(before.reader.keys()) != set(after.reader.keys()):
        raise ValueError(f"{style}: el conjunto de tablas cambió")
    for tag in sorted(before.reader.keys()):
        old, new = before.reader[tag], after.reader[tag]
        if tag == "head":
            same_rest = all(old[s] == new[s] for s in HEAD_FIELDS)
            if not same_rest:
                raise ValueError(f"{style}: head cambió fuera de fontRevision/checkSumAdjustment")
            tables[tag] = {"estado": "cambia" if old != new else "idéntica",
                           "campos": ["fontRevision", "checkSumAdjustment"],
                           "fontRevision": [old[4:8].hex(), new[4:8].hex()]}
        elif tag == "name":
            tables[tag] = {"estado": "cambia", "bytes": [len(old), len(new)]}
        elif old != new:
            raise ValueError(f"{style}: la tabla {tag} cambió")
        else:
            tables[tag] = {"estado": "idéntica"}
    old_names, new_names = records(before), records(after)
    tables["name"]["registros"] = {
        key: {"0.007": old_names.get(key), "0.009": new_names.get(key) if int(key.split("/")[0]) != 13
              else f"<texto OFL completo, {len(new_names[key])} caracteres>"}
        for key in sorted(set(old_names) | set(new_names), key=lambda k: tuple(map(int, k.split("/"))))
        if old_names.get(key) != new_names.get(key)}
    return tables


def build(output=RELEASE):
    output = Path(output).resolve()
    forbidden = [ROOT / "build/0.006", ROOT / "build/0.007", ROOT / "build/0.008", ROOT / "build/0.009",
                 ROOT / "baselines",
                 ROOT / "build/phase7", ROOT / "build/phase8"]
    if any(output == f or output.is_relative_to(f) for f in forbidden):
        raise ValueError("La candidata 0.009 no puede escribirse sobre versiones históricas")
    digests = source_digests()
    report = {}
    for style in STYLES_AND_VARIABLE:
        data = source_bytes(style, digests)
        with TTFont(BytesIO(data), checkChecksums=2, recalcTimestamp=False, recalcBBoxes=False) as font:
            apply(font, style)
            stream = BytesIO()
            font.save(stream)
        target = face_path(style, output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(stream.getvalue())
        with TTFont(BytesIO(data)) as before, TTFont(target, checkChecksums=2) as after:
            report[style] = compare(before, after, style)
    return report


def write_sums(output=RELEASE):
    lines = [f"{sha256(face_path(s, output).read_bytes()).hexdigest()}  {face_path(s, output).relative_to(ROOT)}"
             for s in sorted(STYLES_AND_VARIABLE)]
    (output / "SHA256SUMS").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=RELEASE)
    args = parser.parse_args()
    report = build(args.output)
    if args.output.resolve() == RELEASE:
        write_sums()
        from phase9.common import write_json
        write_json(OUT / "tablas.json", report)


if __name__ == "__main__":
    main()
