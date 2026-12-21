# Sumi-eMono 0.010

**From a notebook to a terminal.**

Sumi-eMono
Designed by Keiko.
Copyright (c) 2026 kitasa-elburakku.
Font software licensed under SIL Open Font License 1.1.
Original project tools licensed under MIT.
Reserved Font Name: Sumi-eMono.

[English](README.md)

Sumi-eMono es una tipografía monoespaciada original para programación, terminales e interfaces. Keiko la dibujó a partir de su propia caligrafía.

- Dos familias: **Sumi-eMono**, con 77 ligaduras de programación en `calt` que conservan una celda por carácter, y **Sumi-eMono NL**, el mismo dibujo sin ligaduras de programación.
- Cinco pesos estáticos por familia: Light 300, Regular 400, Medium 500, SemiBold 600 y Bold 700.
- Una fuente variable por familia, con eje `wght` de 300 a 700 (400 por defecto).
- 1027 caracteres Unicode por cara; 1110 glifos en Sumi-eMono y 1032 en Sumi-eMono NL.
- 17 marcas combinantes.
- Funciones opcionales: cero con punto (`cv01` o `zero`), `case`, `sups`, `subs`, `sinf` y `frac`.
- Celda de 600 unidades sobre un eme de 1000.
- Sin cursiva.

Proyecto, código fuente y documentación: https://github.com/kitasael-burakku/Sumi-eMono. El código fuente de esta versión es el repositorio en la etiqueta `v0.010`, publicado también como `Sumi-eMono-0.010-source.zip`. Para reproducirla, ejecuta `git clone https://github.com/kitasael-burakku/Sumi-eMono.git`, `cd Sumi-eMono` y `git checkout v0.010`, y sigue la sección de compilación del README del repositorio con Python 3.14 (`python3.14 -m venv .venv`).

## Este paquete

La versión 0.010 tiene cinco paquetes de fuentes:

- `Sumi-eMono-0.010-static.zip`: las cinco caras estáticas de Sumi-eMono.
- `Sumi-eMono-0.010-variable.zip`: la fuente variable de Sumi-eMono.
- `Sumi-eMonoNL-0.010-static.zip`: las cinco caras estáticas de Sumi-eMono NL.
- `Sumi-eMonoNL-0.010-variable.zip`: la fuente variable de Sumi-eMono NL.
- `Sumi-eMono-0.010-web.zip`: los doce WOFF2 de las dos familias, para la web.

De cada familia, instala solo una forma: las estáticas o la variable, no las dos. Las dos familias se pueden instalar a la vez. Todos los paquetes contienen:

| Archivo | Contenido |
|---|---|
| `fonts/` | Los archivos TTF (WOFF2 en el paquete web) |
| `SHA256SUMS` | SHA-256 de los archivos de fuente |
| `install.sh` | Instalador por usuario para Linux (no en el paquete web) |
| `examples/` | Ejemplos de configuración para Kitty, Fontconfig, QML y CSS (solo CSS en el paquete web) |
| `OFL.txt`, `OFL-FAQ.txt` | Licencia de las fuentes y su FAQ oficial |
| `LICENSE-MIT.txt` | Licencia del instalador y de los ejemplos |
| `LICENSING.md` | Qué licencia cubre cada archivo |
| `FONTLOG.txt` | Información de la fuente e historial de versiones |
| `README.md`, `LEEME.md` | Este documento, en inglés y en español |

## Instalación en Linux, para una sola cuenta y sin permisos de administración

```sh
cd Sumi-eMono-0.010-static        # o la carpeta de otro paquete de fuentes
sha256sum -c SHA256SUMS
sh install.sh install --dry-run   # muestra lo que haría, sin cambiar nada
sh install.sh install             # copia en ~/.local/share/fonts/sumi-emono-static/ y ejecuta fc-cache
sh install.sh status
fc-list 'Sumi\-eMono' family style
```

Los demás paquetes de fuentes se instalan en `~/.local/share/fonts/sumi-emono-variable/`, `sumi-emono-nl-static/` o `sumi-emono-nl-variable/`. El instalador:

- comprueba `SHA256SUMS`;
- guarda un manifiesto con el hash de cada archivo;
- nunca sobrescribe archivos que no instaló él;
- no instala a la vez la estática y la variable de una familia;
- actualiza en su sitio una 0.009 que instaló él mismo, salvo que hayas cambiado sus archivos.

Para desinstalar:

```sh
sh install.sh uninstall sumi-emono-static   # o: sumi-emono-variable, sumi-emono-nl-static, sumi-emono-nl-variable
```

Solo borra los archivos de su manifiesto cuyo hash no ha cambiado.

**Versiones anteriores.** Mantén instalada una sola versión de Sumi-eMono: 0.010, 0.009 y la histórica «Sumi eMono» 0.007 (con espacio) comparten los nombres PostScript. Si el instalador encuentra una copia histórica instalada a mano, avisa y no la toca. Bórrala tú después de revisar `sh install.sh status`, que la lista como `ajena`.

**Arch Linux.** El repositorio tiene los PKGBUILD de `ttf-sumi-emono`, `ttf-sumi-emono-variable`, `ttf-sumi-emono-nl` y `ttf-sumi-emono-nl-variable` en `packaging/arch/`. Compílalos tú, preferiblemente en un chroot limpio. No se distribuyen paquetes binarios y no están en AUR.

**Web.** Sirve los WOFF2 de `Sumi-eMono-0.010-web.zip` y decláralos con `@font-face`, como en `examples/sumi-emono.css`.

**Otros sistemas.** Solo se ha probado en Linux. Windows y macOS **no se han probado**.

## Configuración

Kitty:

```conf
font_family      family="Sumi-eMono" style="Regular"
bold_font        family="Sumi-eMono" style="Bold"
italic_font      family="Sumi-eMono" style="Regular"
bold_italic_font family="Sumi-eMono" style="Bold"
```

Con la variable, usa `family="Sumi-eMono" wght=400`, o cualquier peso de 300 a 700. Para la edición sin ligaduras, escribe `family="Sumi-eMono NL"`. En Qt/QML, usa `font.family: "Sumi-eMono"`. Para desactivar las ligaduras, desactiva `calt` o usa Sumi-eMono NL. En Kitty, usa `disable_ligatures always`. Para el cero con punto, activa `cv01` (en Kitty, `font_features Sumi-eMono-Regular +cv01`; en CSS, `font-feature-settings: "cv01" 1`).

**Patrones de Fontconfig.** En la sintaxis de patrones de Fontconfig (`fc-match`, `fc-list` y los programas que leen un patrón como texto), el guion inicia una lista de tamaños, así que `Sumi-eMono` se lee como la familia «Sumi». Escribe `Sumi\-eMono` o `:family=Sumi-eMono`. En el XML de Fontconfig, en Kitty, Qt, Pango y CSS, el nombre se escribe tal cual.

## Limitaciones conocidas

- **Sin cursiva.** Las aplicaciones que piden cursiva inclinan la vertical de forma sintética (observado en Qt, Chromium y Pango) o muestran una cara vertical (Kitty con `italic_font auto` muestra la Medium).
- **Sin hinting.** Las fuentes no llevan instrucciones TrueType.
- **Sin caracteres CJK.** El chino, el japonés y el coreano los dibuja una fuente de respaldo que elige tu sistema. En una prueba con Fontconfig y Pango fue Noto Sans Mono CJK. Cómo se alinean esos caracteres con la celda de 600 unidades depende de la aplicación y de la fuente de respaldo, y no se ha probado en terminales.
- **Plataformas probadas.** Solo se ha validado en Linux: Fontconfig, FreeType, HarfBuzz, Kitty 0.51, Qt 6.12, FontForge y Chromium 159 sin ventana, más una revisión a mano en Kitty y Neovim. No se han probado Windows, macOS, GTK en una sesión real, otros terminales y editores, ni navegadores con ventana.
- **Dibujo.** `0` y `O` se distinguen algo menos que en 0.009 (el cero con punto está disponible). Los puntos de `...` y `::` son tenues a 9–9,25 pt, y `ẞ` se parece a `ß` a tamaños de terminal.
- **Acentos sobre el ascendente.** El circunflejo de Â, Ĉ, Ĝ y ĥ sube hasta 13 unidades por encima del ascendente. Los motores probados no lo recortan.
- **Registros de nombre.** En cada familia, la Regular estática y la variable comparten los nombres de familia y de estilo. Instala solo una de las dos formas.

## Licencia

Las fuentes, FONTLOG y esta documentación se distribuyen bajo la **SIL Open Font License 1.1** (`OFL.txt`), con el nombre reservado **«Sumi-eMono»**. El nombre reservado es una condición de la OFL, **no una marca registrada**: según la OFL 1.1, una versión modificada solo puede usarlo con autorización expresa y escrita del titular correspondiente. El instalador y los ejemplos de configuración se distribuyen bajo la **licencia MIT** (`LICENSE-MIT.txt`). `LICENSING.md` indica qué archivos cubre cada licencia.
