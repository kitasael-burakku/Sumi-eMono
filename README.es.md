# Sumi-eMono

**From a notebook to a terminal.**

[English](README.md)

Sumi-eMono
Designed by Keiko.
Copyright (c) 2026 kitasa-elburakku.
Font software licensed under SIL Open Font License 1.1.
Original project tools licensed under MIT.
Reserved Font Name: Sumi-eMono.

Sumi-eMono es una tipografía monoespaciada original para programación, terminales e interfaces. Keiko la dibujó a partir de su propia caligrafía. Todos los glifos se dibujaron para este proyecto: ningún contorno procede de otra fuente.

Este repositorio contiene los maestros, las herramientas y las pruebas que reconstruyen byte a byte **Sumi-eMono 0.010** desde sus maestros UFO: las familias **Sumi-eMono** y **Sumi-eMono NL**, en TTF y WOFF2. La 0.009, primera versión pública, sigue disponible en la etiqueta `v0.009`.

Repositorio: https://github.com/kitasael-burakku/Sumi-eMono

![Cinco pesos](specimens/phase7/cinco-pesos.svg)

## Diseño

Cada letra parte de una muestra manuscrita de la diseñadora. La cuadrícula guía el dibujo, pero no se calca: se conservan las formas, los remates y las proporciones de la escritura, ajustados para leerse bien a tamaños de terminal.

- Geometría redondeada, ligeramente orgánica: mayúsculas estructuradas y minúsculas de trazo humano.
- Trazos limpios y contraste moderado, pensados para tamaños pequeños.
- Los caracteres que se confunden con facilidad se mantienen distintos: `0 O o`, `1 I l L i`, `J j`, `5 S s`, `2 Z z`, `8 B`, `6 G`, `rn m`, `0 Ø ø ∅`. El cero conserva su óvalo manuscrito con una diagonal dentro, y hay un cero con punto opcional. La I mayúscula lleva barras horizontales.
- La ligadura `~>`, una onda con punta de flecha, es la firma de la familia.

## Familias

| | **Sumi-eMono** | **Sumi-eMono NL** |
|---|---|---|
| Ligaduras de programación | 77, activas por defecto | ninguna |
| Caracteres Unicode | 1027 | 1027 |
| Glifos por cara | 1110 | 1032 |
| Archivos | `Sumi-eMono-*.ttf`, `Sumi-eMono-*.woff2` | `Sumi-eMonoNL-*.ttf`, `Sumi-eMonoNL-*.woff2` |

**Sumi-eMono NL** tiene el mismo dibujo, las mismas métricas, la misma composición Unicode y las mismas funciones opcionales, sin las ligaduras de programación. Las dos familias tienen nombres distintos y se pueden instalar a la vez.

## Características

- Cinco pesos estáticos y una fuente variable (`wght` 300–700) por familia, en TTF y, para la web, en WOFF2.
- 1027 caracteres Unicode en cada cara, con el mismo orden de glifos y el mismo `cmap` en todas las caras de una familia.
- 77 ligaduras de programación en `calt` (Sumi-eMono). Cada una conserva una celda por carácter.
- 17 marcas combinantes con posicionamiento `mark`/`mkmk` y composiciones `ccmp`, de modo que los textos en NFC y en NFD se dibujan igual.
- Funciones opcionales: `cv01` y `zero` (cero con punto), `case`, `sups`, `subs`, `sinf` y `frac`.
- Dibujo de cajas, bloques y patrones Braille que ocupan toda la celda.
- Métricas fijas: UPM 1000 y avance de 600 unidades en todo carácter ordinario. Las marcas combinantes tienen avance cero, y cada ligadura mide lo mismo que su secuencia. Altura x 470, altura de mayúsculas 630, ascendente tipográfico 790 y descendente −240, sin interlineado adicional (`USE_TYPO_METRICS`).
- Sin cursiva ni oblicua.

## Novedades de 0.010

![Glifos nuevos y redibujados](specimens/0.010/cambios.svg)

- **Cero:** se conserva el óvalo manuscrito y la diagonal queda ahora dentro de él, así que `0`, `Ø`, `ø` y `∅` se distinguen mejor. Hay un cero con punto con `cv01` o `zero`.
- **`∅`** redibujado, distinto de `Ø`, `ø` y `0` a tamaños de terminal.
- **`<=>`** y **`|>`, `<|`, `||>`, `<||`** redibujados.
- **38 flechas y ondas más largas:** de `---->` a `<------>`, de `====>` a `<=======` y de `~~~>` a `<~~~~~~>`, hasta ocho celdas. Con nueve signos o más quedan separados.
- **Puntuación vecina:** un `.`, `:`, `?` o `$` junto a una flecha ya no impide que se ligue (`x.->y`, `$a?->b`, el nullsafe `?->` de PHP, `--->.`). El signo conserva su celda y su glifo.
- **18 caracteres nuevos:** `Ș ș Ț ț ẞ ₴ ₱ ―` y los símbolos de teclado y terminal `␣ ⌃ ⇧ ⌫ ⌦ ⏎ ⎋ ⏻ ⌘ ⌥`.
- **Funciones nuevas:** `case` (`¡ ¿` a la altura de las mayúsculas), `sups`, `subs`, `sinf`, `frac`, `zero` y `cv01`.
- **Ediciones nuevas:** Sumi-eMono NL y archivos WOFF2 de las dos familias.
- Se retiraron cinco variantes antiguas sin diferencia visual.

El resto de los glifos, las métricas y las 39 ligaduras de 0.009 no cambian. Keiko aprobó la 0.010 tras revisarla en Kitty y Neovim.

## Pesos

| Estilo | `wght` | Sumi-eMono | Sumi-eMono NL |
|---|---:|---|---|
| Light | 300 | `Sumi-eMono-Light.ttf` | `Sumi-eMonoNL-Light.ttf` |
| Regular | 400 | `Sumi-eMono-Regular.ttf` | `Sumi-eMonoNL-Regular.ttf` |
| Medium | 500 | `Sumi-eMono-Medium.ttf` | `Sumi-eMonoNL-Medium.ttf` |
| SemiBold | 600 | `Sumi-eMono-SemiBold.ttf` | `Sumi-eMonoNL-SemiBold.ttf` |
| Bold | 700 | `Sumi-eMono-Bold.ttf` | `Sumi-eMonoNL-Bold.ttf` |

`Sumi-eMono-Variable.ttf` y `Sumi-eMonoNL-Variable.ttf` tienen un eje `wght` continuo de 300 a 700, con 400 como valor predeterminado y las mismas cinco instancias con nombre. Cada archivo existe también como `.woff2`.

![Eje de peso](specimens/phase7/eje-wght.svg)

## Ligaduras

Las 77 ligaduras de Sumi-eMono están en `calt` y se activan por defecto. Cada una conserva una celda por carácter, así que el texto que copias, buscas o editas no cambia:

```
~> <~ <~> ~~> <~~ <~~> ~>> <<~ ~~>> <<~~
~~~> ~~~~> ~~~~~> ~~~~~~> ~~~~~~~> <~~~ <~~~~ <~~~~~ <~~~~~~ <~~~~~~~
<~~~> <~~~~> <~~~~~> <~~~~~~>
-> <- --> <-- ---> <--- <-> <-->
----> -----> ------> -------> <---- <----- <------ <-------
<---> <----> <-----> <------>
=> ==> ===> <== <=== <=> <==>
====> =====> ======> =======> <==== <===== <====== <=======
<===> <====> <=====> <======>
|-> <-| |=> <=| >= <= != !==
|> <| ||> <|| ... ::
```

Otras 64 secuencias se dejan separadas a propósito, entre ellas `==`, `===`, `&&`, `||`, `++`, `//` y `<!--`. Para desactivar las ligaduras, desactiva `calt` en tu aplicación o usa Sumi-eMono NL. En Kitty, usa `disable_ligatures always`, o `disable_ligatures cursor` para separarlas solo bajo el cursor.

![Las 77 ligaduras, en Sumi-eMono y en Sumi-eMono NL](specimens/0.010/ligaduras.svg)

## Funciones opcionales

| Función | Efecto |
|---|---|
| `cv01`, `zero` | Cero con punto |
| `case` | `¡` y `¿` a la altura de las mayúsculas |
| `sups`, `subs`, `sinf` | Cifras en superíndice y subíndice |
| `frac` | Fracciones como `1/2` |

## Cobertura Unicode

Estos bloques están completos:

- Latín básico
- Suplemento Latin-1
- Latín extendido A
- Dibujo de cajas
- Elementos de bloque
- Patrones Braille

Hay cobertura parcial de:

- `Ș ș Ț ț` rumanas con coma inferior y la eszett mayúscula `ẞ`;
- griego monotónico y símbolos griegos técnicos;
- 17 marcas combinantes;
- puntuación general;
- superíndices y subíndices;
- símbolos monetarios, incluidos `₴` y `₱`;
- flechas;
- operadores matemáticos;
- formas geométricas;
- símbolos de interfaz, teclado y terminal (`⌘ ⌥ ⌃ ⇧ ⏎ ⎋ ⌫ ⌦ ␣ ⏻`).

No hay tabla `MATH`, ni griego politónico, ni otros sistemas de escritura. La lista bloque a bloque de los 1009 caracteres de 0.009 está en [docs/FASE-7-COBERTURA.md](docs/FASE-7-COBERTURA.md). La 0.010 añade los 18 caracteres de [Novedades de 0.010](#novedades-de-0010).

![Cobertura por bloque](specimens/phase7/cobertura.svg)

Los especímenes se dibujan como contornos a partir de las fuentes compiladas. `specimens/0.010/` muestra la 0.010 (`make specimens` lo vuelve a dibujar). Los demás nombran la compilación con la que se generaron: 0.007 en `specimens/phase7/`, y 0.005 en el catálogo de ligaduras de `specimens/phase4/`, que muestra las 39 ligaduras originales. Sus glifos no cambian en 0.010, salvo los de [Novedades de 0.010](#novedades-de-0010).

## Instalación

De cada familia, instala **una sola** forma: las cinco caras estáticas **o** la fuente variable. Con las dos instaladas, las aplicaciones ven caras duplicadas con el mismo nombre. Sumi-eMono y Sumi-eMono NL se pueden instalar a la vez. Mantén instalada una sola versión de Sumi-eMono (no 0.009 y 0.010 a la vez, ni la histórica **Sumi eMono 0.007**, con espacio): comparten los nombres PostScript.

La versión `v0.010` de este repositorio ([Releases](https://github.com/kitasael-burakku/Sumi-eMono/releases)) ofrece:

| Archivo | Contenido |
|---|---|
| `Sumi-eMono-0.010-static.zip` | Sumi-eMono: cinco TTF estáticos, licencias, FONTLOG, instalador, README y LEEME, ejemplos de configuración |
| `Sumi-eMono-0.010-variable.zip` | Sumi-eMono: el TTF variable y los mismos documentos |
| `Sumi-eMonoNL-0.010-static.zip` | Sumi-eMono NL: cinco TTF estáticos y los mismos documentos |
| `Sumi-eMonoNL-0.010-variable.zip` | Sumi-eMono NL: el TTF variable y los mismos documentos |
| `Sumi-eMono-0.010-web.zip` | Los doce WOFF2 de las dos familias, licencias, FONTLOG, README y LEEME y un ejemplo CSS |
| `Sumi-eMono-0.010-source.zip` | Este repositorio en la etiqueta `v0.010`: maestros, herramientas, pruebas y documentación |
| `SHA256SUMS` | SHA-256 de los seis ZIP |

El código fuente de la versión es el repositorio en la etiqueta `v0.010`. `make dist` reconstruye los seis ZIP byte a byte a partir de una compilación (ver [Compilación](#compilación)). No se distribuyen paquetes binarios.

### Linux, para una sola cuenta y sin permisos de administración

```sh
sha256sum -c SHA256SUMS --ignore-missing
unzip Sumi-eMono-0.010-static.zip
cd Sumi-eMono-0.010-static
sh install.sh install --dry-run   # muestra lo que haría, sin cambiar nada
sh install.sh install             # copia en ~/.local/share/fonts/sumi-emono-static/ y ejecuta fc-cache
sh install.sh status
fc-list 'Sumi\-eMono' family style
```

Los demás paquetes de fuentes funcionan igual y se instalan en `~/.local/share/fonts/sumi-emono-variable/`, `sumi-emono-nl-static/` o `sumi-emono-nl-variable/`. El instalador:

- comprueba `SHA256SUMS`;
- guarda un manifiesto con el hash de cada archivo;
- nunca sobrescribe archivos que no instaló él;
- no instala a la vez la estática y la variable de una familia;
- actualiza en su sitio una 0.009 que instaló él mismo, salvo que hayas cambiado sus archivos.

Si encuentra una «Sumi eMono» histórica instalada a mano, avisa y no toca esos archivos.

Para desinstalar:

```sh
sh install.sh uninstall sumi-emono-static   # o: sumi-emono-variable, sumi-emono-nl-static, sumi-emono-nl-variable
```

Solo borra los archivos de su manifiesto cuyo hash no ha cambiado.

### Arch Linux

[packaging/arch/](packaging/arch/) contiene cuatro PKGBUILD: `ttf-sumi-emono` (estática) y `ttf-sumi-emono-variable` para Sumi-eMono, y `ttf-sumi-emono-nl` y `ttf-sumi-emono-nl-variable` para Sumi-eMono NL. El paquete estático y el variable de cada familia son alternativas en conflicto, y las dos familias se pueden instalar a la vez. Sus licencias son `OFL-1.1-RFN` y `MIT`. Ninguno está en AUR y no se distribuyen paquetes binarios. Su `source` es el ZIP correspondiente de la versión `v0.010`, comprobado con `sha256sums`. Para compilar desde un ZIP que ya tengas, colócalo junto al PKGBUILD o en `SRCDEST`.

Compila el paquete en un chroot limpio o en una máquina virtual con Arch, por ejemplo con [devtools](https://gitlab.archlinux.org/archlinux/devtools):

```sh
cd packaging/arch/ttf-sumi-emono      # o ttf-sumi-emono-variable, ttf-sumi-emono-nl, ttf-sumi-emono-nl-variable
pkgctl build                          # chroot limpio (devtools); o bien: makepkg
sudo pacman -U ttf-sumi-emono-0.010-1-any.pkg.tar.zst
sudo pacman -R ttf-sumi-emono         # desinstalar
```

Un `ttf-sumi-emono` 0.009 compilado con el PKGBUILD de `v0.009` se actualiza con `pacman -U` y el paquete 0.010.

### Web

`Sumi-eMono-0.010-web.zip` trae los WOFF2 en `fonts/` y un ejemplo CSS en `examples/sumi-emono.css`. Ajusta las rutas de `url()` al lugar desde el que sirvas los archivos:

```css
@font-face {
  font-family: "Sumi-eMono";
  src: url("fonts/Sumi-eMono-Variable.woff2") format("woff2");
  font-weight: 300 700;
  font-display: swap;
}
code, pre { font-family: "Sumi-eMono", ui-monospace, monospace; }
```

### Otros sistemas

Solo se ha probado en Linux. Windows y macOS **no se han probado**, y no se declara compatibilidad con ellos.

## Configuración

Kitty (`kitty.conf`):

```conf
font_family      family="Sumi-eMono" style="Regular"
bold_font        family="Sumi-eMono" style="Bold"
italic_font      family="Sumi-eMono" style="Regular"
bold_italic_font family="Sumi-eMono" style="Bold"
# font_features Sumi-eMono-Regular +cv01   # cero con punto
```

Con la variable, usa `family="Sumi-eMono" wght=400`, o cualquier peso de 300 a 700. Para la edición sin ligaduras, escribe `family="Sumi-eMono NL"`. En Qt/QML, usa `font.family: "Sumi-eMono"`. En CSS, `font-feature-settings: "cv01" 1` da el cero con punto.

**Patrones de Fontconfig.** En la sintaxis de patrones de Fontconfig (`fc-match`, `fc-list` y los programas que leen un patrón como texto), el guion inicia una lista de tamaños, así que `Sumi-eMono` se lee como la familia «Sumi». Escribe `Sumi\-eMono` o `:family=Sumi-eMono`. En el XML de Fontconfig, en Kitty, Qt, Pango y CSS, el nombre se escribe tal cual.

Hay más ejemplos para Kitty, Fontconfig, QML y CSS en [docs/publico/examples/](docs/publico/examples/).

## Compilación

Dependencias:

- Python 3.14. Las pruebas de cobertura fijan Unicode 16.0.0, la versión de `unicodedata` en Python 3.14.
- GNU Make, `sha256sum` y `find`.
- Los paquetes de Python fijados en `requirements.txt`, instalados en un entorno virtual: fontTools 4.69.1, uharfbuzz 0.57.0, Pillow 13.0.0, skia-pathops 0.9.2, numpy 2.5.5, brotli 1.2.1 (WOFF2) y freetype-py 2.5.1 (rasterizado en las pruebas).
- Opcionalmente, `hb-shape` (utilidades de HarfBuzz) para `make shape-check`.

```sh
git clone https://github.com/kitasael-burakku/Sumi-eMono.git
cd Sumi-eMono
git checkout v0.010
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make PYTHON=.venv/bin/python fonts      # build/0.010/: static/, variable/, nl/ y web/
make PYTHON=.venv/bin/python test       # comprobaciones de la versión y suites de fase 7 y fase 10
make shape-check                        # opcional, necesita hb-shape (utilidades de HarfBuzz)
make PYTHON=.venv/bin/python specimens  # opcional: vuelve a dibujar specimens/0.010/
make PYTHON=.venv/bin/python dist       # los seis ZIP de la versión y SHA256SUMS en dist/v0.010/
make clean
```

`make fonts` ejecuta la cadena completa y comprueba cada paso contra un manifiesto SHA-256 fijado:

1. el maestro cúbico Regular da la referencia 0.005;
2. los tres maestros de 0.006;
3. los tres maestros de 0.007 en `sources/phase7/`, de los que salen cinco caras estáticas y la variable;
4. 0.007, que solo cambia la tabla `name`;
5. 0.009, que solo cambia la tabla `name` y `head.fontRevision`;
6. los tres maestros de 0.010 en `sources/phase10/`, comprobados contra su generador de `scripts/phase10/`, de los que salen Sumi-eMono, Sumi-eMono NL y los WOFF2;
7. la candidata 0.010 aprobada, con el digest de su manifiesto fijado;
8. 0.010, que solo cambia la tabla `name`.

Los 24 archivos de `build/0.010/` (12 TTF y 12 WOFF2) son idénticos, byte a byte, a los de la versión oficial listada en [build/0.010/SHA256SUMS](build/0.010/SHA256SUMS). Todo se escribe en `build/`. No se instala nada.

`make test` regenera las caras de 0.006 con las que compara la suite de fase 7. Después comprueba:

- la etapa 0.009, como en la versión `v0.009`: sus bytes, tablas y registros de nombre, y la suite de fase 7 (la matriz de 10 609 pares de conflictos, el barrido de 81 posiciones del eje de peso, NFC y NFD, marcas, geometría y superposiciones);
- los bytes de 0.010 y su reproducción desde la candidata aprobada;
- las tablas y los registros de nombre de las dos familias, y sus métricas frente a 0.009;
- los WOFF2, que se descomprimen en los TTF oficiales sin pérdidas;
- la suite de fase 10 sobre `build/0.010`: las 77 ligaduras y la matriz de 19 881 pares, el cero y `∅`, los caracteres y funciones nuevos, el barrido de peso y la edición NL.

Diez pruebas aparecen como **omitidas**. No se cuentan como superadas:

| Prueba omitida | Motivo |
|---|---|
| `BaselineTests.test_experimental_paths_only` (fase 7) | Comprueba las rutas de la compilación experimental. La sustituye `ReleaseTests`, que comprueba los archivos oficiales |
| `MetricsTests.test_protected_metrics_and_metadata` (fase 7) | Comprueba los nombres de la 0.007 experimental. La sustituye `ReleaseTests.test_tables_and_names` |
| `InterpolationTests.test_reproducible_sources_and_binaries` (fase 7) | Comprueba la compilación experimental contra sus fuentes. La sustituyen `ReleaseTests` y los manifiestos fijados de `make fonts` |
| `CorrectionTests` (4 pruebas sobre ď, 7K.1, fase 7) | Comparan con una instantánea congelada del desarrollo (7K) que no se distribuye |
| `Sources.test_experimental_output_only` (fase 10) | Comprueba las rutas y los nombres de la compilación experimental. La sustituye `ReleaseTests` de `check_release_010.py` |
| `Editions.test_woff2_round_trip` (fase 10) | Lee el informe de navegador de la compilación experimental. La sustituye `ReleaseTests.test_web` |
| `Editions.test_nerd_variant_keeps_the_original_and_the_icons` (fase 10) | Comprueba la variante Nerd Font Mono, que no forma parte de este repositorio |

Los puntos de entrada de las pruebas son [tests/public/check_release_010.py](tests/public/check_release_010.py) y [tests/public/check_release_009.py](tests/public/check_release_009.py).

## Modificar la tipografía

Las fuentes editables de 0.010 son los tres maestros UFO (Light, Regular y Bold) y el designspace de `sources/phase10/`. `scripts/phase10/extend.py` los generó a partir de los maestros de `sources/phase7/` y de los módulos de dibujo de `scripts/phase10/`, y `make fonts` comprueba que siguen coincidiendo. Los maestros de `sources/masters/`, `sources/phase6/` y `sources/phase7/` son las etapas anteriores contra las que valida la compilación.

Después de editar `sources/phase10/`, `make experimental` compila tu versión en `build/phase10/` (Sumi-eMono NL en `build/phase10/nl/`). Esa compilación sigue comprobando que los glifos heredados de 0.009 conservan sus contornos, así que cambiarlos exige ajustar también las comprobaciones de `scripts/phase10/`. `make fonts` se detiene a propósito en los manifiestos fijados, porque el resultado ya no es Sumi-eMono 0.010.

Según la OFL 1.1, **una versión modificada solo puede usar el nombre reservado «Sumi-eMono» con autorización expresa y escrita del titular correspondiente**. Sin esa autorización, dale otro nombre de familia antes de distribuirla. Consulta [OFL.txt](OFL.txt) y [OFL-FAQ.txt](OFL-FAQ.txt).

## Estructura del repositorio

| Ruta | Contenido |
|---|---|
| `sources/` | Maestros UFO y archivos designspace, más los datos de bloques Unicode |
| `scripts/` | Compilador (`build_font.py`), módulos de compilación y versión, `package_release.py` (ZIP de la versión) y `specimens_010.py` (especímenes de 0.010) |
| `tests/` | Suites de fase 7 y fase 10 y comprobaciones públicas de la versión |
| `build/` | Solo los manifiestos SHA-256 fijados. Las salidas de compilación no se versionan |
| `packaging/` | Instalador por usuario, PKGBUILD de Arch y textos oficiales de licencia con los que se comprueban los archivos de licencia |
| `docs/` | Tabla de cobertura, README y LEEME de los paquetes de la versión y ejemplos de configuración |
| `specimens/` | Especímenes originales seleccionados |

Los nombres de carpeta como `phase6`, `phase7` y `phase10` corresponden a las etapas de desarrollo del diseño.

## Licencias

| Qué | Licencia |
|---|---|
| Software tipográfico: los TTF y WOFF2, los maestros UFO, los designspace y FONTLOG | [SIL Open Font License 1.1](OFL.txt), con el nombre reservado **«Sumi-eMono»** |
| Documentación tipográfica y especímenes originales seleccionados | OFL 1.1, como parte del *Font Software* |
| Herramientas propias: scripts, pruebas, Makefile, instalador, PKGBUILD, ejemplos de configuración, `requirements.txt` y `.gitignore` | [MIT](LICENSE-MIT.txt) |
| `sources/phase7/ucd/Blocks-16.0.0.txt`: datos de la Unicode Character Database 16.0.0, © Unicode, Inc., sin modificar, para comprobar la cobertura por bloque | [Unicode License v3](LICENSE-UNICODE.txt) (`Unicode-3.0`), sin relicenciar |
| `OFL-FAQ.txt`, `LICENSE-UNICODE.txt` y `packaging/licenses/upstream/` | Los términos de sus titulares, sin modificar |

[LICENSING.md](LICENSING.md) asigna una licencia a cada archivo del repositorio y de los ZIP de la versión. El nombre reservado es una condición de la OFL. **No es una marca registrada.** fontTools, uharfbuzz, Pillow, skia-pathops, numpy, brotli, freetype-py y las demás herramientas externas conservan sus licencias y no se incluyen aquí.

## Atribución

- Diseño: **Keiko**.
- Titular del copyright: **kitasa-elburakku**, 2026.
- Historial de versiones: [FONTLOG.txt](FONTLOG.txt).

Las versiones anteriores a 0.009 se llamaban «Sumi eMono», con espacio. No se distribuyen aquí y no reciben la licencia de forma retroactiva.

## Limitaciones conocidas

- **Plataformas probadas.** Solo se ha validado en Linux. Las comprobaciones automáticas de 0.010 cubrieron Fontconfig, FreeType, HarfBuzz, Kitty 0.51, Qt 6.12 (offscreen), FontForge y Chromium 159 sin ventana, y Keiko la revisó en Kitty y Neovim. No se han probado Windows (GDI y DirectWrite), macOS, GTK en una sesión real, otros terminales y editores, ni navegadores con ventana.
- **Sin cursiva.** Sumi-eMono no tiene cursiva ni oblicua propias. Qt, Chromium y Pango inclinan la vertical de forma sintética. Con `italic_font auto`, Kitty muestra la Medium vertical.
- **Sin hinting.** Las fuentes no llevan instrucciones TrueType. Se evaluó el hinting automático y no se adoptó: atenuaba los puntos de `...` y `::` a 9–9,25 pt, y el hinting ligero habitual en Linux lo ignora.
- **Sin caracteres CJK.** El chino, el japonés y el coreano los dibuja una fuente de respaldo que elige el sistema. En una prueba con Fontconfig y Pango fue Noto Sans Mono CJK. Cómo se alinean esos caracteres con la celda de 600 unidades depende de la aplicación y de la fuente de respaldo, y no se ha probado en terminales.
- **Dibujo.** `0` y `O` se distinguen algo menos que en 0.009 (el cero con punto está disponible). Los puntos de `...` y `::` siguen tenues a 9–9,25 pt. `ẞ` se parece a `ß` a tamaños de terminal. El triángulo de `|>` y `<|` es pequeño, igual que los huecos de `₱` en Bold. Las ondas largas comprimen o expanden su periodo hasta un 13,5 %.
- **Kitty** dibuja por su cuenta los caracteres de cajas, bloques y Braille.
- **Acentos sobre el ascendente.** El circunflejo de Â, Ĉ, Ĝ y ĥ sube hasta 13 unidades por encima del ascendente tipográfico. Los motores probados no lo recortan.
- **Patrones de Fontconfig.** `Sumi-eMono` debe escaparse en la sintaxis de patrones (ver [Configuración](#configuración)). No se han probado los programas que leen un patrón como texto.
- **Nombres PostScript compartidos.** La histórica Sumi eMono 0.007, 0.009 y 0.010 comparten los nombres PostScript: mantén instalada solo una. Con 0.007 y 0.009 instaladas a la vez, una configuración de Kitty por nombre PostScript mezcló archivos de las dos versiones. Por nombre de familia, no.
- **Registros de nombre.** En cada familia, la Regular estática y la variable comparten los IDs de nombre 1 y 2. Si se instalan las dos, la elección entre ellas es ambigua.
- **Metadatos para Windows.** `ulCodePageRange` vale 0. Light, Medium y SemiBold no tienen el bit REGULAR de `fsSelection`, y `achVendID` es `????`. No se ha observado ningún efecto en Linux. Estos campos se mantienen sin cambios desde 0.009 a propósito.
- **Registros de nombre vacíos.** Los de marca, fabricante y URL (IDs 7, 8, 11 y 12) están vacíos a propósito.
- **Ubicación de la licencia.** Los maestros UFO no llevan la licencia en `fontinfo.plist`. Escribirla allí cambiaría la cadena de compilación fijada. La licencia se aplica mediante `OFL.txt` y `LICENSING.md`.
