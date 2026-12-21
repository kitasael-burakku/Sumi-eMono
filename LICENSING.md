# Sumi-eMono · licencias / licensing

Sumi-eMono
Designed by Keiko.
Copyright (c) 2026 kitasa-elburakku.
Font software licensed under SIL Open Font License 1.1.
Original project tools licensed under MIT.
Reserved Font Name: Sumi-eMono.

## Español

Este documento asigna una licencia a cada archivo de este repositorio y de los paquetes ZIP de cada versión. Cada archivo pertenece a un solo grupo.

| Grupo | Licencia | Archivos |
|---|---|---|
| Software tipográfico original | **SIL Open Font License 1.1** ([OFL.txt](OFL.txt)), con el nombre reservado **«Sumi-eMono»** (SPDX `OFL-1.1-RFN`) | Los TTF y WOFF2 de Sumi-eMono y Sumi-eMono NL 0.010 (`fonts/` de los paquetes ZIP y `build/0.010/` tras compilar) y los TTF de Sumi-eMono 0.009, etapa intermedia de la compilación (`build/0.009/`); los maestros UFO, los designspace y `generated.json` de `sources/masters/`, `sources/phase6/`, `sources/phase7/` y `sources/phase10/`; [FONTLOG.txt](FONTLOG.txt), [OFL.txt](OFL.txt), `build/0.010/SHA256SUMS`, `build/0.009/SHA256SUMS` y `build/phase9k/0.009/SHA256SUMS` |
| Documentación tipográfica propia | **OFL 1.1**, como parte del *Font Software* (la definición de la OFL incluye la documentación) | README.md, README.es.md, este documento, `docs/FASE-7-COBERTURA.md`, `docs/publico/README.en.md`, `docs/publico/README.es.md` (README y LEEME de los paquetes ZIP) y `packaging/licenses/upstream/ORIGEN.md` |
| Especímenes originales seleccionados | **OFL 1.1** | `specimens/phase4/catalogo.svg`, `specimens/phase7/{cinco-pesos,eje-wght,cobertura}.svg` y `specimens/0.010/{cambios,ligaduras}.svg`. Están dibujados solo con glifos de Sumi |
| Herramientas propias | **MIT** ([LICENSE-MIT.txt](LICENSE-MIT.txt)) | `scripts/`, `tests/`, Makefile, `packaging/install/` (instalador, `install.sh` en los ZIP), `packaging/arch/` (PKGBUILD y .SRCINFO), `docs/publico/examples/` (configuraciones de ejemplo de Kitty, Fontconfig, QML y CSS), requirements.txt, .gitignore y [LICENSE-MIT.txt](LICENSE-MIT.txt) |
| Datos de Unicode | **Unicode License v3** ([LICENSE-UNICODE.txt](LICENSE-UNICODE.txt), SPDX `Unicode-3.0`), © Unicode, Inc. **No se relicencian** | `sources/phase7/ucd/Blocks-16.0.0.txt`: el `Blocks.txt` de la Unicode Character Database 16.0.0, idéntico byte a byte al oficial y con su aviso de copyright original. Las herramientas lo usan para comprobar la cobertura por bloque. No forma parte de los TTF ni de los paquetes de fuentes (solo del ZIP de fuentes, que copia el repositorio) |
| Textos oficiales de licencia | Los de sus titulares, sin modificar | [OFL-FAQ.txt](OFL-FAQ.txt) (SIL Global), [LICENSE-UNICODE.txt](LICENSE-UNICODE.txt) (Unicode, Inc.) y `packaging/licenses/upstream/` (OFL y FAQ de SIL Global, MIT de la lista SPDX, y su `SHA256SUMS`) |
| Manifiestos de las entregas históricas | **Sin licencia retroactiva** | `build/0.006/SHA256SUMS`, `build/0.007/SHA256SUMS`, `build/phase6/SHA256SUMS` y `build/phase7/SHA256SUMS`. Son listas de sumas SHA-256 que la compilación usa como comprobación. Los archivos que listan solo existen como salidas intermedias de `make` y no se distribuyen |

**Origen de la licencia de Unicode.** `LICENSE-UNICODE.txt` es el texto de https://www.unicode.org/license.txt (Unicode License v3), sin modificar. Unicode no publica un archivo de licencia propio para la versión 16.0.0. Sus condiciones de uso (https://www.unicode.org/copyright.html), a las que remite la cabecera del propio archivo de datos, someten todos los *Data Files* a la Unicode License v3.

**Nombre reservado.** «Sumi-eMono» es un *Reserved Font Name*: conforme a la OFL 1.1, una versión modificada solo puede usarlo con autorización expresa y escrita del titular correspondiente. **No es una marca registrada** ni presupone ningún registro.

**Versiones históricas.** Las versiones 0.001 a 0.008 se llamaban «Sumi eMono» y **no reciben la licencia de forma retroactiva**. Ni este repositorio ni sus paquetes contienen esas versiones, ninguna variante Nerd Font ni iconos de terceros. La versión 0.009 sigue publicada en la etiqueta `v0.009`.

**Dependencias.** fontTools, uharfbuzz, Pillow, skia-pathops, numpy, brotli, freetype-py (con FreeType) y las demás herramientas externas conservan sus licencias. No se incluyen en este proyecto.

## English

This document assigns a licence to every file in this repository and in the ZIP packages of each release. Each file belongs to exactly one group.

| Group | Licence | Files |
|---|---|---|
| Original font software | **SIL Open Font License 1.1** ([OFL.txt](OFL.txt)), Reserved Font Name **"Sumi-eMono"** (SPDX `OFL-1.1-RFN`) | The Sumi-eMono and Sumi-eMono NL 0.010 TTF and WOFF2 files (`fonts/` in the ZIP packages, and `build/0.010/` after a build) and the Sumi-eMono 0.009 TTFs, an intermediate stage of the build (`build/0.009/`); the UFO masters, designspace files and `generated.json` in `sources/masters/`, `sources/phase6/`, `sources/phase7/` and `sources/phase10/`; [FONTLOG.txt](FONTLOG.txt), [OFL.txt](OFL.txt), `build/0.010/SHA256SUMS`, `build/0.009/SHA256SUMS` and `build/phase9k/0.009/SHA256SUMS` |
| Own typographic documentation | **OFL 1.1**, as part of the Font Software (the OFL definition includes documentation) | README.md, README.es.md, this file, `docs/FASE-7-COBERTURA.md`, `docs/publico/README.en.md`, `docs/publico/README.es.md` (README and LEEME of the ZIP packages) and `packaging/licenses/upstream/ORIGEN.md` |
| Selected original specimens | **OFL 1.1** | `specimens/phase4/catalogo.svg`, `specimens/phase7/{cinco-pesos,eje-wght,cobertura}.svg` and `specimens/0.010/{cambios,ligaduras}.svg`, drawn only with Sumi glyphs |
| Own tools | **MIT** ([LICENSE-MIT.txt](LICENSE-MIT.txt)) | `scripts/`, `tests/`, Makefile, `packaging/install/` (the installer, `install.sh` in the ZIPs), `packaging/arch/` (PKGBUILDs and .SRCINFO), `docs/publico/examples/` (Kitty, Fontconfig, QML and CSS configuration examples), requirements.txt, .gitignore and [LICENSE-MIT.txt](LICENSE-MIT.txt) |
| Unicode data | **Unicode License v3** ([LICENSE-UNICODE.txt](LICENSE-UNICODE.txt), SPDX `Unicode-3.0`), © Unicode, Inc. **Not relicensed** | `sources/phase7/ucd/Blocks-16.0.0.txt`: `Blocks.txt` from the Unicode Character Database 16.0.0, byte-identical to the official file and with its original copyright notice. The tools use it to check block coverage. It is not part of the TTFs or of the font packages (only of the source ZIP, which copies the repository) |
| Official licence texts | Their holders' terms, unchanged | [OFL-FAQ.txt](OFL-FAQ.txt) (SIL Global), [LICENSE-UNICODE.txt](LICENSE-UNICODE.txt) (Unicode, Inc.) and `packaging/licenses/upstream/` (OFL and FAQ by SIL Global, MIT from the SPDX list, and their `SHA256SUMS`) |
| Manifests of historical releases | **No retroactive licence** | `build/0.006/SHA256SUMS`, `build/0.007/SHA256SUMS`, `build/phase6/SHA256SUMS` and `build/phase7/SHA256SUMS`. They are lists of SHA-256 digests that the build checks against. The files they list exist only as intermediate `make` outputs and are not distributed |

**Origin of the Unicode licence.** `LICENSE-UNICODE.txt` is the text of https://www.unicode.org/license.txt (Unicode License v3), unchanged. Unicode publishes no separate licence file for version 16.0.0. Its terms of use (https://www.unicode.org/copyright.html), which the data file's own header points to, place all Data Files under the Unicode License v3.

**Reserved Font Name.** "Sumi-eMono" is a Reserved Font Name: under OFL 1.1, a Modified Version may use it only with the explicit written permission of the corresponding Copyright Holder. **It is not a registered trademark** and does not imply any registration.

**Historical releases.** Releases 0.001 to 0.008 were named "Sumi eMono" and **do not receive the licence retroactively**. This repository and its packages contain none of those releases, no Nerd Font variant and no third-party icons. Release 0.009 remains published at tag `v0.009`.

**Dependencies.** fontTools, uharfbuzz, Pillow, skia-pathops, numpy, brotli, freetype-py (with FreeType) and the other external tools keep their own licences and are not included in this project.
