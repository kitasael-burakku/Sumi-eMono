"""Escribe los glifos de la fase 10 en los maestros editables ``sources/phase10``.

``--initialize`` copia una sola vez los tres UFO y el designspace de
``sources/phase7`` (los maestros de 0.007, que no se modifican nunca).
``generate`` (por defecto) parte siempre de 0.007 y aplica la fase 10:

* **elimina** las variantes antiguas sin uso y sin diferencia visual
  (:data:`REMOVED`, decisión aprobada en la puerta 10A);
* **redibuja** los glifos aprobados para cambiar (:data:`REPLACED`): el cero
  Z1, ``∅`` (E1), ``<=>`` y la familia de tuberías;
* **añade** al final del orden de glifos las flechas y ondas largas, el cero
  con punto (Z2) y la ampliación 10G;
* reescribe ``lib.plist`` (ligaduras), ``features.fea`` (0.007 más las
  funciones nuevas) y los nombres experimentales 0.010.

El resto de los glifos de 0.007 no se reescribe. Cada archivo escrito queda
registrado con su SHA-256 en ``sources/phase10/generated.json``; una
ejecución posterior se niega a sobrescribir un archivo cambiado a mano salvo
con ``--force``. ``--check`` solo compara.
"""
import argparse
from hashlib import sha256
import json
import plistlib
import shutil
import sys
from types import SimpleNamespace

from fontTools.ufoLib import UFOReader
from fontTools.ufoLib.filenames import userNameToFileName
from fontTools.ufoLib.glifLib import writeGlyphToString

from build_font import LIGATURE_KEY
from phase7 import strokes
from phase10 import operators, symbols, waves, zero
from phase10.arrows import long_arrows, stretched_points
from phase10.common import FAMILY, MASTERS, PHASE7_SOURCE, PS, RECORD, SOURCE, VERSION, ufo
from phase10.drawing import Glyph, Master, make_compatible, signature
from phase10.features import extra_features, overlay_names

# Variantes de refinamiento de la fase 1B: sin código, sin función OpenType y
# casi idénticas al glifo por defecto (FASE-10, hallazgos).
REMOVED = ("zero.alt", "one.alt", "l.alt", "l.original", "M.refined")
ORDER = (400, 300, 700)


class GlyphObject:
    def __init__(self, name, glyph, note):
        self.name, self.width = name, glyph.width
        self.unicodes = list(glyph.unicodes)
        self.anchors = [{"name": k, "x": round(x), "y": round(y)} for k, (x, y) in sorted(glyph.anchors.items())]
        self.lib = {"com.sumiEmono.phase10": note}
        self._glyph = glyph

    def drawPoints(self, pen):
        for contour in self._glyph.contours:
            pen.beginPath()
            for x, y, kind in contour:
                pen.addPoint((round(x), round(y)), segmentType=kind)
            pen.endPath()
        for base, dx, dy in self._glyph.components:
            pen.addComponent(base, (1, 0, 0, 1, round(dx), round(dy)))


class Recorder:
    def __init__(self, force=False, check=False):
        self.force, self.check = force, check
        self.record = json.loads(RECORD.read_text("utf-8")) if RECORD.exists() else {}
        self.skipped, self.differences = [], []

    def _editable(self, path, key):
        if not path.exists() or self.force:
            return True
        current, recorded = sha256(path.read_bytes()).hexdigest(), self.record.get(key)
        phase7 = PHASE7_SOURCE / key
        untouched_copy = phase7.exists() and phase7.read_bytes() == path.read_bytes()
        return current == recorded or untouched_copy

    def write(self, path, data):
        key = str(path.relative_to(SOURCE))
        if self.check:
            if not path.exists() or path.read_bytes() != data:
                self.differences.append(key)
            return
        if path.exists() and path.read_bytes() == data:
            self.record[key] = sha256(data).hexdigest()
            return
        if not self._editable(path, key):
            self.skipped.append(key)
            return
        path.write_bytes(data)
        self.record[key] = sha256(data).hexdigest()

    def remove(self, path):
        key = str(path.relative_to(SOURCE))
        if self.check:
            if path.exists():
                self.differences.append(f"{key} (debe eliminarse)")
            return
        if path.exists():
            if not self._editable(path, key):
                self.skipped.append(key)
                return
            path.unlink()
        self.record.pop(key, None)

    def save(self):
        if not self.check:
            RECORD.write_text(json.dumps(dict(sorted(self.record.items())), indent=1) + "\n", "utf-8")


def initialize():
    if SOURCE.exists():
        raise SystemExit(f"{SOURCE} ya existe: no se vuelve a copiar")
    SOURCE.mkdir(parents=True)
    for weight in MASTERS:
        shutil.copytree(ufo(weight, PHASE7_SOURCE), ufo(weight))
    designspace = (PHASE7_SOURCE / "Sumi-eMono.designspace").read_text("utf-8")
    (SOURCE / "Sumi-eMono.designspace").write_text(
        designspace.replace("Sumi eMono 007 Experimental", FAMILY)
                   .replace("Sumi-eMono-007Experimental", PS), "utf-8")
    print(f"Copiados los maestros de 0.007 en {SOURCE}")


# ---------------------------------------------------------------------------
# Glifos de la fase 10 en los tres maestros

def _per_master(builder):
    return {weight: builder(Master(weight)) for weight in ORDER}


def _check_compatible(name, glyphs):
    reference = signature(glyphs[400])
    for weight in (300, 700):
        if signature(glyphs[weight]) != reference:
            raise SystemExit(f"{name}: estructura distinta en {MASTERS[weight]}")


def phase10_glyphs():
    """(sustituidos, añadidos, ligaduras nuevas, métodos), todos compatibles.

    ``sustituidos`` y ``añadidos`` son ``{nombre: ({peso: Glyph}, nota)}``.
    """
    replaced, added, ligatures, methods = {}, {}, {}, {}

    def approved_unicodes(name):
        return Master(400).approved(name).unicodes

    # Cero Z1 (sustituye al cero) y Z2 (variante con punto).
    replaced["zero"] = (_per_master(zero.zero_z1), "Z1: contorno manuscrito de 0.007, diagonal interior")
    added["zero.dotted"] = (_per_master(zero.zero_z2), "Z2: cero con punto (zero, cv01)")

    # ∅ (E1) y el resto de glifos dibujados.
    for name, (codes, builder, wght) in symbols.DRAWN.items():
        method, glyphs = make_compatible(name, _per_master(builder), wght)
        methods[name] = method
        for glyph in glyphs.values():
            glyph.unicodes = codes
        target = replaced if name == "emptyset" else added
        target[name] = (glyphs, f"dibujado (trazo, {method})")
    for name, (codes, builder) in symbols.COMPOSED.items():
        glyphs = _per_master(builder)
        for glyph in glyphs.values():
            glyph.unicodes = codes
        added[name] = (glyphs, "compuesto de glifos aprobados")
    for name, builder in symbols.CASE.items():
        added[name] = (_per_master(builder), "forma para mayúsculas (case)")

    # <=> y tuberías redibujadas.
    for name, builder in operators.BUILDERS.items():
        replaced[name] = (_per_master(builder), "redibujada: identidad del operador")

    # Flechas y ondas largas.
    for sequence, name, base, extra in long_arrows():
        glyphs = {}
        for weight in ORDER:
            glyph_set = UFOReader(ufo(weight, PHASE7_SOURCE)).getGlyphSet()
            contours = [[(x, y, kind) for (x, y), kind, _ in c] for c in stretched_points(glyph_set, base, extra)]
            glyphs[weight] = Glyph(contours=contours, width=600)
        added[name] = (glyphs, f"{base} + {extra} celdas")
        ligatures[sequence] = name
    for sequence, name, base, extra in waves.long_waves():
        regular, k, _ = waves.stretched_wave(Master(400), base, extra)
        glyphs = {400: regular}
        for weight in (300, 700):
            glyphs[weight] = waves.stretched_wave(Master(weight), base, extra, k)[0]
        added[name] = (glyphs, f"{base} + {extra} celdas ({k} periodos insertados)")
        ligatures[sequence] = name

    for name, (glyphs, _) in {**replaced, **added}.items():
        _check_compatible(name, glyphs)
    for name, (glyphs, _) in replaced.items():
        unicodes = approved_unicodes(name)
        for glyph in glyphs.values():
            glyph.unicodes = unicodes
    return replaced, added, ligatures, methods


def generate(force=False, check=False):
    recorder = Recorder(force, check)
    replaced, added, new_ligatures, _ = phase10_glyphs()
    for weight, style in MASTERS.items():
        source, target = ufo(weight, PHASE7_SOURCE), ufo(weight)
        reader = UFOReader(source)
        contents = dict(reader.getGlyphSet().contents)
        lib = reader.readLib()
        order = [name for name in lib["public.glyphOrder"] if name not in REMOVED]
        ligatures = dict(lib[LIGATURE_KEY])
        for name in REMOVED:
            recorder.remove(target / "glyphs" / contents.pop(name))
        taken = {filename.lower() for filename in contents.values()}
        for name, (glyphs, note) in {**replaced, **added}.items():
            if name in added:
                if name in contents:
                    raise ValueError(f"{name} ya existe en 0.007")
                filename = userNameToFileName(name, taken, suffix=".glif")
                taken.add(filename.lower())
                contents[name] = filename
                order.append(name)
            obj = GlyphObject(name, glyphs[weight], note)
            data = writeGlyphToString(name, obj, obj.drawPoints, formatVersion=2, validate=True)
            recorder.write(target / "glyphs" / contents[name], data.encode("utf-8"))
        for sequence, name in new_ligatures.items():
            if sequence in ligatures:
                raise ValueError(f"{sequence!r} ya existe en 0.007")
            ligatures[sequence] = name
        # Glifos que escribió una ejecución anterior y ya no forman parte de la fase.
        listed = set(contents.values()) | {"contents.plist"}
        for orphan in sorted((target / "glyphs").glob("*.glif")):
            key = str(orphan.relative_to(SOURCE))
            if orphan.name not in listed and key in recorder.record:
                recorder.remove(orphan)
        recorder.write(target / "glyphs" / "contents.plist", plistlib.dumps(dict(sorted(contents.items()))))
        lib["public.glyphOrder"] = order
        lib[LIGATURE_KEY] = dict(sorted(ligatures.items()))
        recorder.write(target / "lib.plist", plistlib.dumps(lib))
        features = (source / "features.fea").read_text("utf-8")
        recorder.write(target / "features.fea",
                       (overlay_names(features, REMOVED, [n for n in added if added[n][0][400].unicodes
                                                          or n == "zero.dotted"]) + extra_features()).encode("utf-8"))
        info = plistlib.loads((source / "fontinfo.plist").read_bytes())
        info.update(familyName=FAMILY, versionMinor=10, openTypeNameVersion=f"Version {VERSION} Experimental",
                    openTypeNameDescription="Sumi-eMono 0.010 experimental (fase 10).",
                    openTypeNameUniqueID=f"{PS}-{style};{VERSION}", postscriptFullName=f"{FAMILY} {style}",
                    postscriptFontName=f"{PS}-{style}")
        recorder.write(target / "fontinfo.plist", plistlib.dumps(info))
    recorder.save()
    if recorder.skipped:
        print("Archivos editados a mano conservados (usar --force):", *recorder.skipped, sep="\n  ", file=sys.stderr)
    return recorder.differences if check else recorder.skipped


def summary():
    replaced, added, ligatures, methods = phase10_glyphs()
    return {"eliminados": list(REMOVED), "sustituidos": sorted(replaced), "añadidos": list(added),
            "ligaduras_nuevas": ligatures, "compatibilidad": methods}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--initialize", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.initialize:
        initialize()
    problems = generate(args.force, args.check)
    if args.check and problems:
        raise SystemExit("Las fuentes no coinciden con el generador:\n  " + "\n  ".join(problems))
    print(f"{SOURCE}: coincide con el generador" if args.check else f"Fase 10 escrita en {SOURCE}")


if __name__ == "__main__":
    main()
