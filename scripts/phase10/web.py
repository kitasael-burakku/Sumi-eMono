"""10F · WOFF2 de la experimental 0.010 y pruebas de compatibilidad web.

``build``: comprime con Brotli (``brotli`` en el venv local) las cinco
estáticas, la variable y la edición NL (estáticas y variable) en
``build/phase10/web/``. Las transformaciones de ``glyf``/``loca`` y ``hmtx``
de WOFF2 son sin pérdida.

``check``:

1. **Ida y vuelta.** Cada WOFF2 se descomprime con fontTools y se compara con
   su TTF: mismas tablas, mismos glifos (puntos, componentes e
   instrucciones), mismas métricas y las demás tablas byte a byte.
2. **Navegador.** Chromium sin ventanas carga una página servida en
   127.0.0.1 con ``@font-face`` de cada WOFF2 y de su TTF y comprueba con
   JavaScript que la fuente se carga (``document.fonts``), que no hay
   sustitución, que la anchura de una línea es 0,6 em por carácter con y sin
   ligaduras (``font-feature-settings: "calt" 0``), que los pesos de la
   variable (300…700) conservan la anchura, que el WOFF2 y el TTF dibujan
   los mismos píxeles en un lienzo y que las ligaduras se aplican (y no en la
   edición NL): el texto con ZWNJ entre los signos debe verse distinto. Además
   guarda una captura.

Resultado: ``build/phase10/web/compatibilidad.json`` y ``captura.png``.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import shutil
import subprocess
import threading

from fontTools.ttLib import TTFont

from phase10.common import OUTPUT, STYLES, font_path
from phase10.nl import nl_path

WEB = OUTPUT / "web"


def sources():
    fonts = [font_path(style) for style in (*STYLES.values(), "Variable")]
    fonts += [nl_path(style) for style in (*STYLES.values(), "Variable")]
    return fonts


def build(output=WEB):
    output.mkdir(parents=True, exist_ok=True)
    written = []
    for source in sources():
        font = TTFont(source, recalcTimestamp=False)
        font.flavor = "woff2"
        target = output / (source.stem + ".woff2")
        font.save(target, reorderTables=False)
        written.append(target)
        print(target)
    return written


def _glyphs_equal(a, b):
    glyf_a, glyf_b = a["glyf"], b["glyf"]
    for name in a.getGlyphOrder():
        ga, gb = glyf_a[name], glyf_b[name]
        if ga.numberOfContours != gb.numberOfContours:
            return name
        if ga.isComposite():
            if [(c.glyphName, c.x, c.y) for c in ga.components] != [(c.glyphName, c.x, c.y) for c in gb.components]:
                return name
        elif ga.numberOfContours:
            if (list(ga.coordinates), list(ga.endPtsOfContours), [f & 1 for f in ga.flags]) != \
                    (list(gb.coordinates), list(gb.endPtsOfContours), [f & 1 for f in gb.flags]):
                return name
        if getattr(ga, "program", None) is not None and ga.program.getBytecode() != gb.program.getBytecode():
            return name
    return None


def roundtrip(woff2, ttf):
    original = TTFont(ttf)
    compressed = TTFont(woff2)
    buffer = BytesIO()
    compressed.flavor = None
    compressed.save(buffer)
    buffer.seek(0)
    restored = TTFont(buffer)
    problems = []
    if sorted(original.keys()) != sorted(restored.keys()):
        problems.append(f"tablas {sorted(set(original.keys()) ^ set(restored.keys()))}")
    if original.getGlyphOrder() != restored.getGlyphOrder():
        problems.append("orden de glifos")
    different = _glyphs_equal(original, restored)
    if different:
        problems.append(f"glifo {different}")
    if original["hmtx"].metrics != restored["hmtx"].metrics:
        problems.append("hmtx")
    for tag in original.keys():
        if tag in ("glyf", "loca", "hmtx", "head", "GlyphOrder"):
            continue
        if original.getTableData(tag) != restored.getTableData(tag):
            problems.append(f"tabla {tag}")
    return {"bytes_ttf": Path(ttf).stat().st_size, "bytes_woff2": Path(woff2).stat().st_size,
            "problemas": problems}


PAGE = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>Sumi-eMono 0.010 web</title>
<style>
{faces}
body {{ margin: 16px; background: #fff; color: #111; }}
p {{ font-size: 20px; margin: 4px 0; white-space: pre; }}
</style></head><body>
{lines}
<pre id="out">pendiente</pre>
<script>
const FONTS = {fonts};
const LIGA = "~~~> <=> |> -> != >=";
const BROKEN = Array.from(LIGA).join("\u200c");
const TEXT = "fn f(x) -> u8 {{ x >= 0 && y != 1 }} ~~~> <=> |> ÁÉÍÓÚ ñ 0Oo ∅Øø";
function width(family, features, weight) {{
  const c = document.createElement("canvas").getContext("2d");
  c.font = `${{weight || 400}} 100px "${{family}}"`;
  c.fontKerning = "none";
  return c.measureText(TEXT).width;
}}
function pixels(family, weight, text) {{
  const canvas = document.createElement("canvas");
  canvas.width = 1400; canvas.height = 60;
  const c = canvas.getContext("2d");
  c.fillStyle = "#fff"; c.fillRect(0, 0, 1400, 60);
  c.fillStyle = "#000"; c.font = `${{weight || 400}} 32px "${{family}}"`;
  c.fillText(text || TEXT, 4, 40);
  return Array.from(c.getImageData(0, 0, 1400, 60).data);
}}
function same(a, b) {{ for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false; return true; }}
async function run() {{
  const result = {{}};
  for (const [label, weight] of FONTS) {{
    const families = [label + "-woff2", label + "-ttf"];
    const loaded = [];
    for (const family of families) {{
      const faces = await document.fonts.load(`${{weight}} 20px "${{family}}"`, TEXT);
      loaded.push(faces.length > 0 && document.fonts.check(`${{weight}} 20px "${{family}}"`, TEXT));
    }}
    const expected = TEXT.length * 60;
    const w = width(families[0], null, weight);
    const domOn = document.getElementById(label + "-on").getBoundingClientRect().width;
    const domOff = document.getElementById(label + "-off").getBoundingClientRect().width;
    const entry = {{
      cargada: loaded,
      ancho_lienzo: w, ancho_esperado: expected,
      ancho_dom_con_ligaduras: domOn, ancho_dom_sin_ligaduras: domOff,
      woff2_igual_que_ttf: same(pixels(families[0], weight), pixels(families[1], weight)),
      // Ligaduras en el lienzo: el mismo texto con ZWNJ entre los signos no se liga.
      ligaduras_aplicadas: !same(pixels(families[0], weight, LIGA), pixels(families[0], weight, BROKEN)),
    }};
    if (label.endsWith("Variable")) {{
      entry.pesos = {{}};
      for (const v of [300, 350, 400, 500, 600, 700]) entry.pesos[v] = width(families[0], null, v);
    }}
    result[label] = entry;
  }}
  document.getElementById("out").textContent = JSON.stringify(result);
}}
document.fonts.ready.then(run);
</script></body></html>
"""


def page(fonts):
    faces, lines, labels = [], [], []
    for woff2 in fonts:
        label = woff2.stem
        variable = label.endswith("Variable")
        weight_range = "300 700" if variable else "400"
        for kind, path in (("woff2", woff2.name), ("ttf", f"ttf/{woff2.stem}.ttf")):
            fmt = "woff2" if kind == "woff2" else "truetype"
            faces.append(f'@font-face {{ font-family: "{label}-{kind}"; src: url("{path}") format("{fmt}"); '
                         f'font-weight: {weight_range}; font-display: block; }}')
        text = "fn f(x) -&gt; u8 { x &gt;= 0 &amp;&amp; y != 1 } ~~~&gt; &lt;=&gt; |&gt; ÁÉÍÓÚ ñ 0Oo ∅Øø"
        lines.append(f'<p><span id="{label}-on" style="font-family: \'{label}-woff2\'">{text}</span></p>')
        lines.append(f'<p><span id="{label}-off" style="font-family: \'{label}-woff2\'; '
                     f'font-feature-settings: \'calt\' 0">{text}</span></p>')
        labels.append([label, 400])
    return PAGE.format(faces="\n".join(faces), lines="\n".join(lines), fonts=json.dumps(labels))


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def browser(fonts, output=WEB):
    site = output / "prueba"
    if site.exists():
        shutil.rmtree(site)
    (site / "ttf").mkdir(parents=True)
    for woff2 in fonts:
        shutil.copy2(woff2, site / woff2.name)
        ttf = next(s for s in sources() if s.stem == woff2.stem)
        shutil.copy2(ttf, site / "ttf" / ttf.name)
    (site / "index.html").write_text(page(fonts), "utf-8")
    handler = partial(Quiet, directory=str(site))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_address[1]}/index.html"
    try:
        common = ["chromium", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=20000"]
        dom = subprocess.run([*common, "--dump-dom", url], capture_output=True, text=True, timeout=180).stdout
        subprocess.run([*common, "--window-size=1500,900", f"--screenshot={output / 'captura.png'}", url],
                       capture_output=True, timeout=180)
        version = subprocess.run(["chromium", "--version"], capture_output=True, text=True).stdout.strip()
    finally:
        server.shutdown()
    start = dom.index('<pre id="out">') + len('<pre id="out">')
    data = json.loads(dom[start:dom.index("</pre>", start)].replace("&amp;", "&").replace("&lt;", "<")
                      .replace("&gt;", ">").replace("&quot;", '"'))
    return version, data


def check(output=WEB):
    fonts = sorted(output.glob("*.woff2"))
    report = {"roundtrip": {}, "navegador": {}}
    for woff2 in fonts:
        ttf = next(s for s in sources() if s.stem == woff2.stem)
        report["roundtrip"][woff2.name] = roundtrip(woff2, ttf)
    version, data = browser(fonts, output)
    report["navegador"] = {"version": version, "resultados": data}
    failures = [name for name, r in report["roundtrip"].items() if r["problemas"]]
    for label, entry in data.items():
        expected = entry["ancho_esperado"]
        ok = (all(entry["cargada"]) and abs(entry["ancho_lienzo"] - expected) < 0.5
              and abs(entry["ancho_dom_con_ligaduras"] - entry["ancho_dom_sin_ligaduras"]) < 0.5
              and entry["woff2_igual_que_ttf"]
              and entry["ligaduras_aplicadas"] == ("-NL-" not in label)
              and all(abs(w - expected) < 0.5 for w in entry.get("pesos", {}).values()))
        entry["correcto"] = ok
        if not ok:
            failures.append(label)
    report["fallos"] = failures
    (output / "compatibilidad.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(json.dumps({"fallos": failures, "navegador": version,
                      "woff2": {k: v["bytes_woff2"] for k, v in report["roundtrip"].items()}}, indent=1))
    return not failures


if __name__ == "__main__":
    import sys
    if "--check-only" not in sys.argv:
        build()
    raise SystemExit(not check())
