# Sumi-eMono 0.009

**From a notebook to a terminal.**

Sumi-eMono
Designed by Keiko.
Copyright (c) 2026 kitasa-elburakku.
Font software licensed under SIL Open Font License 1.1.
Original project tools licensed under MIT.
Reserved Font Name: Sumi-eMono.

[English](README.md)

Sumi-eMono es una tipografía monoespaciada original para programación, terminales e interfaces. Keiko la dibujó a partir de su propia caligrafía.

- Cinco pesos estáticos: Light 300, Regular 400, Medium 500, SemiBold 600 y Bold 700.
- Una fuente variable con eje `wght` de 300 a 700 (400 por defecto).
- 1009 caracteres Unicode y 1056 glifos por cara.
- 39 ligaduras de programación en `calt`. Cada una conserva una celda por carácter.
- 17 marcas combinantes.
- Celda de 600 unidades sobre un eme de 1000.
- Sin cursiva.

Proyecto, código fuente y documentación: https://github.com/kitasael-burakku/Sumi-eMono. El código fuente de esta versión es el repositorio en la etiqueta `v0.009`. Para reproducirla, ejecuta `git clone https://github.com/kitasael-burakku/Sumi-eMono.git`, `cd Sumi-eMono` y `git checkout v0.009`, y sigue la sección de compilación del README del repositorio con Python 3.14 (`python3.14 -m venv .venv`).

## Este paquete

Este paquete contiene una de las dos formas de la familia:

- `Sumi-eMono-0.009-static.zip` lleva las cinco caras estáticas.
- `Sumi-eMono-0.009-variable.zip` lleva la fuente variable.

Instala solo una de las dos. Todos los paquetes contienen:

| Archivo | Contenido |
|---|---|
| `fonts/` | Los archivos TTF |
| `SHA256SUMS` | SHA-256 de los TTF |
| `install.sh` | Instalador por usuario para Linux |
| `examples/` | Ejemplos de configuración para Kitty, Fontconfig y QML |
| `OFL.txt`, `OFL-FAQ.txt` | Licencia de las fuentes y su FAQ oficial |
| `LICENSE-MIT.txt` | Licencia del instalador y de los ejemplos |
| `LICENSING.md` | Qué licencia cubre cada archivo |
| `FONTLOG.txt` | Información de la fuente e historial de versiones |
| `README.md`, `LEEME.md` | Este documento, en inglés y en español |

## Instalación en Linux, para una sola cuenta y sin permisos de administración

```sh
cd Sumi-eMono-0.009-static        # o Sumi-eMono-0.009-variable
sha256sum -c SHA256SUMS
sh install.sh install --dry-run   # muestra lo que haría, sin cambiar nada
sh install.sh install             # copia en ~/.local/share/fonts/sumi-emono-static/ y ejecuta fc-cache
sh install.sh status
fc-list 'Sumi\-eMono' family style
```

La variable se instala en `~/.local/share/fonts/sumi-emono-variable/`. El instalador:

- comprueba `SHA256SUMS`;
- guarda un manifiesto con el hash de cada archivo;
- nunca sobrescribe archivos que no instaló él;
- no instala a la vez la estática y la variable.

Para desinstalar:

```sh
sh install.sh uninstall sumi-emono-static   # o: sumi-emono-variable
```

Solo borra los archivos de su manifiesto cuyo hash no ha cambiado.

**Versiones históricas.** No mantengas instaladas a la vez la histórica «Sumi eMono» 0.007 (con espacio) y Sumi-eMono 0.009: comparten los nombres PostScript. Si el instalador encuentra una copia histórica instalada a mano, avisa y no la toca. Bórrala tú después de revisar `sh install.sh status`, que la lista como `ajena`.

**Arch Linux.** El repositorio tiene los PKGBUILD de `ttf-sumi-emono` y `ttf-sumi-emono-variable` en `packaging/arch/`. Compílalos tú, preferiblemente en un chroot limpio. No se distribuyen paquetes binarios y no están en AUR.

**Otros sistemas.** Solo se ha probado en Linux. Windows y macOS **no se han probado**.

## Configuración

Kitty:

```conf
font_family      family="Sumi-eMono" style="Regular"
bold_font        family="Sumi-eMono" style="Bold"
italic_font      family="Sumi-eMono" style="Regular"
bold_italic_font family="Sumi-eMono" style="Bold"
```

Con la variable, usa `family="Sumi-eMono" wght=400`, o cualquier peso de 300 a 700. En Qt/QML, usa `font.family: "Sumi-eMono"`. Para desactivar las ligaduras, desactiva `calt`. En Kitty, usa `disable_ligatures always`.

**Patrones de Fontconfig.** En la sintaxis de patrones de Fontconfig (`fc-match`, `fc-list` y los programas que leen un patrón como texto), el guion inicia una lista de tamaños, así que `Sumi-eMono` se lee como la familia «Sumi». Escribe `Sumi\-eMono` o `:family=Sumi-eMono`. En el XML de Fontconfig, en Kitty, Qt, Pango y CSS, el nombre se escribe tal cual.

## Limitaciones conocidas

- **Sin cursiva.** Las aplicaciones que piden cursiva inclinan la vertical de forma sintética (observado en Qt, Chromium y Pango) o muestran una cara vertical (Kitty con `italic_font auto` muestra la Medium).
- **Sin caracteres CJK.** El chino, el japonés y el coreano los dibuja una fuente de respaldo que elige tu sistema. En una prueba con Fontconfig y Pango fue Noto Sans Mono CJK. Cómo se alinean esos caracteres con la celda de 600 unidades depende de la aplicación y de la fuente de respaldo, y no se ha probado en terminales.
- **Plataformas probadas.** Solo se ha validado en Linux: Fontconfig, FreeType, HarfBuzz, Pango, Kitty 0.51, Qt 6.12 y Chromium 159 sin ventana. No se han probado Windows, macOS, GTK en una sesión real, otros terminales y editores, ni navegadores con ventana.
- **Acentos sobre el ascendente.** Algunas mayúsculas acentuadas (Â, Ĉ, Ĝ, Ĥ) y la ĥ suben hasta 13 unidades por encima del ascendente. Los motores probados no las recortan.
- **Registros de nombre.** La Regular estática y la variable comparten los nombres de familia y de estilo. Instala solo una de las dos formas.

## Licencia

Las fuentes, FONTLOG y esta documentación se distribuyen bajo la **SIL Open Font License 1.1** (`OFL.txt`), con el nombre reservado **«Sumi-eMono»**. El nombre reservado es una condición de la OFL, **no una marca registrada**: según la OFL 1.1, una versión modificada solo puede usarlo con autorización expresa y escrita del titular correspondiente. El instalador y los ejemplos de configuración se distribuyen bajo la **licencia MIT** (`LICENSE-MIT.txt`). `LICENSING.md` indica qué archivos cubre cada licencia.
