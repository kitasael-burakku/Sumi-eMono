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

Este repositorio contiene los maestros, las herramientas y las pruebas que reconstruyen byte a byte **Sumi-eMono 0.009**, la primera versión pública, desde sus maestros UFO.

Repositorio: https://github.com/kitasael-burakku/Sumi-eMono

![Cinco pesos](specimens/phase7/cinco-pesos.svg)

## Diseño

Cada letra parte de una muestra manuscrita de la diseñadora. La cuadrícula guía el dibujo, pero no se calca: se conservan las formas, los remates y las proporciones de la escritura, ajustados para leerse bien a tamaños de terminal.

- Geometría redondeada, ligeramente orgánica: mayúsculas estructuradas y minúsculas de trazo humano.
- Trazos limpios y contraste moderado, pensados para tamaños pequeños.
- Los caracteres que se confunden con facilidad se mantienen distintos: `0 O o`, `1 I l L i`, `J j`, `5 S s`, `2 Z z`, `8 B`, `6 G`, `rn m`. El cero lleva una diagonal y la I mayúscula, barras horizontales.
- La ligadura `~>`, una onda con punta de flecha, es la firma de la familia.

## Características

- Cinco pesos estáticos y una fuente variable (`wght` 300–700).
- 1009 caracteres Unicode y 1056 glifos en cada cara, con el mismo orden de glifos y el mismo `cmap` en todas.
- 39 ligaduras de programación en `calt`. Cada una conserva una celda por carácter.
- 17 marcas combinantes con posicionamiento `mark`/`mkmk` y composiciones `ccmp`, de modo que los textos en NFC y en NFD se dibujan igual.
- Dibujo de cajas, bloques y patrones Braille que ocupan toda la celda.
- Métricas fijas: UPM 1000 y avance de 600 unidades en todo carácter ordinario. Las marcas combinantes tienen avance cero, y cada ligadura mide lo mismo que su secuencia. Altura x 470, altura de mayúsculas 630, ascendente tipográfico 790 y descendente −240, sin interlineado adicional (`USE_TYPO_METRICS`).
- Sin cursiva ni oblicua.

## Pesos

| Estilo | `wght` | Archivo estático |
|---|---:|---|
| Light | 300 | `Sumi-eMono-Light.ttf` |
| Regular | 400 | `Sumi-eMono-Regular.ttf` |
| Medium | 500 | `Sumi-eMono-Medium.ttf` |
| SemiBold | 600 | `Sumi-eMono-SemiBold.ttf` |
| Bold | 700 | `Sumi-eMono-Bold.ttf` |

`Sumi-eMono-Variable.ttf` tiene un eje `wght` continuo de 300 a 700, con 400 como valor predeterminado y las mismas cinco instancias con nombre.

![Eje de peso](specimens/phase7/eje-wght.svg)

## Ligaduras

Las 39 ligaduras están en `calt` y se activan por defecto. Cada una conserva una celda por carácter, así que el texto que copias, buscas o editas no cambia:

```
~> <~ <~> ~~> <~~ <~~> ~>> <<~ ~~>> <<~~
-> <- --> <-- ---> <--- <-> <-->
=> ==> ===> <== <=== <=> <==>
|-> <-| |=> <=| >= <= != !==
|> <| ||> <|| ... ::
```

Otras 64 secuencias se dejan separadas a propósito, entre ellas `==`, `===`, `&&`, `||`, `++`, `//` y `<!--`. Para desactivar las ligaduras, desactiva `calt` en tu aplicación. En Kitty, usa `disable_ligatures always`, o `disable_ligatures cursor` para separarlas solo bajo el cursor.

![Catálogo de ligaduras](specimens/phase4/catalogo.svg)

## Cobertura Unicode

Estos bloques están completos:

- Latín básico
- Suplemento Latin-1
- Latín extendido A
- Dibujo de cajas
- Elementos de bloque
- Patrones Braille

Hay cobertura parcial de:

- griego monotónico y símbolos griegos técnicos;
- 17 marcas combinantes;
- puntuación general;
- superíndices y subíndices;
- símbolos monetarios;
- flechas;
- operadores matemáticos;
- formas geométricas;
- símbolos de interfaz.

No hay tabla `MATH`, ni griego politónico, ni otros sistemas de escritura. La lista completa, bloque a bloque, está en [docs/FASE-7-COBERTURA.md](docs/FASE-7-COBERTURA.md).

![Cobertura por bloque](specimens/phase7/cobertura.svg)

Los especímenes se dibujan como contornos a partir de la fuente compilada. Sus rótulos nombran la compilación con la que se generaron: 0.007, o 0.005 en el catálogo de ligaduras. Sumi-eMono 0.009 tiene exactamente los mismos contornos, métricas, funciones OpenType y repertorio que 0.007. Solo cambian los nombres, la versión y los registros de licencia.

## Instalación

Instala **una sola** forma: las cinco caras estáticas **o** la fuente variable. Con las dos instaladas, las aplicaciones ven caras duplicadas con el mismo nombre. No mantengas instaladas a la vez la histórica **Sumi eMono 0.007** (con espacio) y **Sumi-eMono 0.009**: comparten los nombres PostScript.

La versión `v0.009` de este repositorio ([Releases](https://github.com/kitasael-burakku/Sumi-eMono/releases)) ofrece:

| Archivo | Contenido |
|---|---|
| `Sumi-eMono-0.009-static.zip` | Cinco TTF estáticos, licencias, FONTLOG, instalador, README y LEEME, ejemplos de configuración |
| `Sumi-eMono-0.009-variable.zip` | El TTF variable y los mismos documentos |
| `SHA256SUMS` | SHA-256 de los dos ZIP |

El código fuente de la versión es el repositorio en la etiqueta `v0.009`. `make dist` reconstruye los dos ZIP byte a byte a partir de una compilación (ver [Compilación](#compilación)). No se distribuyen paquetes binarios.

### Linux, para una sola cuenta y sin permisos de administración

```sh
sha256sum -c SHA256SUMS --ignore-missing
unzip Sumi-eMono-0.009-static.zip
cd Sumi-eMono-0.009-static
sh install.sh install --dry-run   # muestra lo que haría, sin cambiar nada
sh install.sh install             # copia en ~/.local/share/fonts/sumi-emono-static/ y ejecuta fc-cache
sh install.sh status
fc-list 'Sumi\-eMono' family style
```

Para la variable, haz lo mismo con `Sumi-eMono-0.009-variable.zip`. Se instala en `~/.local/share/fonts/sumi-emono-variable/`. El instalador:

- comprueba `SHA256SUMS`;
- guarda un manifiesto con el hash de cada archivo;
- nunca sobrescribe archivos que no instaló él;
- no instala a la vez la estática y la variable.

Si encuentra una «Sumi eMono» histórica instalada a mano, avisa y no toca esos archivos.

Para desinstalar:

```sh
sh install.sh uninstall sumi-emono-static   # o: sumi-emono-variable
```

Solo borra los archivos de su manifiesto cuyo hash no ha cambiado.

### Arch Linux

[packaging/arch/](packaging/arch/) contiene dos PKGBUILD, `ttf-sumi-emono` (estática) y `ttf-sumi-emono-variable`. Son alternativas en conflicto, con licencias `OFL-1.1-RFN` y `MIT`. Ninguno está en AUR y no se distribuyen paquetes binarios. Su `source` es el ZIP correspondiente de la versión `v0.009`, comprobado con `sha256sums`. Para compilar desde un ZIP que ya tengas, colócalo junto al PKGBUILD o en `SRCDEST`.

Compila el paquete en un chroot limpio o en una máquina virtual con Arch, por ejemplo con [devtools](https://gitlab.archlinux.org/archlinux/devtools):

```sh
cd packaging/arch/ttf-sumi-emono      # o ttf-sumi-emono-variable
pkgctl build                          # chroot limpio (devtools); o bien: makepkg
sudo pacman -U ttf-sumi-emono-0.009-1-any.pkg.tar.zst
sudo pacman -R ttf-sumi-emono         # desinstalar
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
```

Con la variable, usa `family="Sumi-eMono" wght=400`, o cualquier peso de 300 a 700. En Qt/QML, usa `font.family: "Sumi-eMono"`.

**Patrones de Fontconfig.** En la sintaxis de patrones de Fontconfig (`fc-match`, `fc-list` y los programas que leen un patrón como texto), el guion inicia una lista de tamaños, así que `Sumi-eMono` se lee como la familia «Sumi». Escribe `Sumi\-eMono` o `:family=Sumi-eMono`. En el XML de Fontconfig, en Kitty, Qt, Pango y CSS, el nombre se escribe tal cual.

Hay más ejemplos para Kitty, Fontconfig y QML en [docs/publico/examples/](docs/publico/examples/).

## Compilación

Dependencias:

- Python 3.14. Las pruebas de cobertura fijan Unicode 16.0.0, la versión de `unicodedata` en Python 3.14.
- GNU Make, `sha256sum` y `find`.
- Los paquetes de Python fijados en `requirements.txt`, instalados en un entorno virtual: fontTools 4.69.1, uharfbuzz 0.57.0, Pillow 13.0.0, skia-pathops 0.9.2 y numpy 2.5.5.
- Opcionalmente, `hb-shape` (utilidades de HarfBuzz) para `make shape-check`.

```sh
git clone https://github.com/kitasael-burakku/Sumi-eMono.git
cd Sumi-eMono
git checkout v0.009
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make PYTHON=.venv/bin/python fonts    # build/0.009/{static,variable}/
make PYTHON=.venv/bin/python test     # comprobaciones de la versión y suite de fase 7
make shape-check                      # opcional, necesita hb-shape (utilidades de HarfBuzz)
make PYTHON=.venv/bin/python dist     # ZIP de la versión y SHA256SUMS en dist/v0.009/
make clean
```

`make fonts` ejecuta la cadena completa y comprueba cada paso contra un manifiesto SHA-256 fijado:

1. el maestro cúbico Regular da la referencia 0.005;
2. los tres maestros de 0.006;
3. los tres maestros de 0.007 en `sources/phase7/`, de los que salen cinco caras estáticas y la variable;
4. 0.007, que solo cambia la tabla `name`;
5. 0.009, que solo cambia la tabla `name` y `head.fontRevision`.

Los seis TTF de `build/0.009/` son idénticos, byte a byte, a los de la versión oficial listada en [build/0.009/SHA256SUMS](build/0.009/SHA256SUMS). Todo se escribe en `build/`. No se instala nada.

`make test` regenera las caras de 0.006 con las que compara la suite de fase 7. Después comprueba:

- los bytes de 0.009 y su reproducción desde 0.007;
- las tablas y los registros de nombre;
- la suite sobre `build/0.009`:
  - la matriz de 10 609 pares de conflictos de ligaduras;
  - el barrido de 81 posiciones del eje de peso;
  - NFC y NFD;
  - marcas, geometría y superposiciones.

Siete pruebas aparecen como **omitidas**. No se cuentan como superadas:

| Prueba omitida | Motivo |
|---|---|
| `BaselineTests.test_experimental_paths_only` | Comprueba las rutas de la compilación experimental. La sustituye `ReleaseTests`, que comprueba los archivos oficiales |
| `MetricsTests.test_protected_metrics_and_metadata` | Comprueba los nombres de la 0.007 experimental. La sustituye `ReleaseTests.test_tables_and_names` |
| `InterpolationTests.test_reproducible_sources_and_binaries` | Comprueba la compilación experimental contra sus fuentes. La sustituyen `ReleaseTests` y los manifiestos fijados de `make fonts` |
| `CorrectionTests` (4 pruebas sobre ď, 7K.1) | Comparan con una instantánea congelada del desarrollo (7K) que no se distribuye |

El punto de entrada de las pruebas es [tests/public/check_release_009.py](tests/public/check_release_009.py).

## Modificar la tipografía

Las fuentes editables son los tres maestros UFO (Light, Regular y Bold) y el designspace de `sources/phase7/`. Los maestros de `sources/masters/` y `sources/phase6/` son las etapas anteriores contra las que valida la compilación.

Después de editar `sources/phase7/`, `make experimental` compila tu versión en `build/phase7/`. `make fonts` se detiene a propósito en el manifiesto fijado, porque el resultado ya no es Sumi-eMono 0.009.

Según la OFL 1.1, **una versión modificada solo puede usar el nombre reservado «Sumi-eMono» con autorización expresa y escrita del titular correspondiente**. Sin esa autorización, dale otro nombre de familia antes de distribuirla. Consulta [OFL.txt](OFL.txt) y [OFL-FAQ.txt](OFL-FAQ.txt).

## Estructura del repositorio

| Ruta | Contenido |
|---|---|
| `sources/` | Maestros UFO y archivos designspace, más los datos de bloques Unicode |
| `scripts/` | Compilador (`build_font.py`), módulos de compilación y versión, y `package_release.py` (ZIP de la versión) |
| `tests/` | Suite de fase 7 y comprobaciones públicas de la versión |
| `build/` | Solo los manifiestos SHA-256 fijados. Las salidas de compilación no se versionan |
| `packaging/` | Instalador por usuario, PKGBUILD de Arch y textos oficiales de licencia con los que se comprueban los archivos de licencia |
| `docs/` | Tabla de cobertura y ejemplos de configuración |
| `specimens/` | Especímenes originales seleccionados |

Los nombres de carpeta como `phase6` y `phase7` corresponden a las etapas de desarrollo del diseño.

## Licencias

| Qué | Licencia |
|---|---|
| Software tipográfico: los TTF, los maestros UFO, los designspace y FONTLOG | [SIL Open Font License 1.1](OFL.txt), con el nombre reservado **«Sumi-eMono»** |
| Documentación tipográfica y especímenes originales seleccionados | OFL 1.1, como parte del *Font Software* |
| Herramientas propias: scripts, pruebas, Makefile, instalador, PKGBUILD, ejemplos de configuración, `requirements.txt` y `.gitignore` | [MIT](LICENSE-MIT.txt) |
| `sources/phase7/ucd/Blocks-16.0.0.txt`: datos de la Unicode Character Database 16.0.0, © Unicode, Inc., sin modificar, para comprobar la cobertura por bloque | [Unicode License v3](LICENSE-UNICODE.txt) (`Unicode-3.0`), sin relicenciar |
| `OFL-FAQ.txt`, `LICENSE-UNICODE.txt` y `packaging/licenses/upstream/` | Los términos de sus titulares, sin modificar |

[LICENSING.md](LICENSING.md) asigna una licencia a cada archivo del repositorio y de los ZIP de la versión. El nombre reservado es una condición de la OFL. **No es una marca registrada.** fontTools, uharfbuzz, Pillow, skia-pathops, numpy y las demás herramientas externas conservan sus licencias y no se incluyen aquí.

## Atribución

- Diseño: **Keiko**.
- Titular del copyright: **kitasa-elburakku**, 2026.
- Historial de versiones: [FONTLOG.txt](FONTLOG.txt).

Las versiones anteriores a 0.009 se llamaban «Sumi eMono», con espacio. No se distribuyen aquí y no reciben la licencia de forma retroactiva.

## Limitaciones conocidas

- **Plataformas probadas.** Solo se ha validado en Linux: Fontconfig, FreeType, HarfBuzz, Pango, Kitty 0.51, Qt 6.12 y Chromium 159 sin ventana. No se han probado Windows (GDI y DirectWrite), macOS, GTK en una sesión real, otros terminales y editores, ni navegadores con ventana.
- **Sin cursiva.** Sumi-eMono no tiene cursiva ni oblicua propias. Qt, Chromium y Pango inclinan la vertical de forma sintética. Con `italic_font auto`, Kitty muestra la Medium vertical.
- **Sin caracteres CJK.** El chino, el japonés y el coreano los dibuja una fuente de respaldo que elige el sistema. En una prueba con Fontconfig y Pango fue Noto Sans Mono CJK. Cómo se alinean esos caracteres con la celda de 600 unidades depende de la aplicación y de la fuente de respaldo, y no se ha probado en terminales.
- **Kitty** dibuja por su cuenta los caracteres de cajas, bloques y Braille.
- **Acentos sobre el ascendente.** El circunflejo de algunas mayúsculas y de `ĥ` (por ejemplo Â, Ĉ, Ĝ, Ĥ, ĥ) sube hasta 13 unidades por encima del ascendente tipográfico. Los motores probados no lo recortan.
- **Patrones de Fontconfig.** `Sumi-eMono` debe escaparse en la sintaxis de patrones (ver [Configuración](#configuración)). No se han probado los programas que leen un patrón como texto.
- **Nombres PostScript compartidos con 0.007.** No instales la histórica Sumi eMono 0.007 junto con 0.009. Con las dos instaladas, una configuración de Kitty por nombre PostScript mezcló archivos de las dos versiones. Por nombre de familia, no.
- **Registros de nombre.** La Regular estática y la variable comparten los IDs de nombre 1 y 2. Si se instalan las dos, la elección entre ellas es ambigua.
- **Metadatos para Windows.** `ulCodePageRange` vale 0. Light, Medium y SemiBold no tienen el bit REGULAR de `fsSelection`, y `achVendID` es `????`. No se ha observado ningún efecto en Linux. Estos campos se mantienen sin cambios en 0.009 a propósito.
- **Registros de nombre vacíos.** Los de marca, fabricante y URL (IDs 7, 8, 11 y 12) están vacíos a propósito.
- **Ubicación de la licencia.** Los maestros UFO no llevan la licencia en `fontinfo.plist`. Escribirla allí cambiaría la cadena de compilación fijada. La licencia se aplica mediante `OFL.txt` y `LICENSING.md`.
