# Sumi-eMono

**From a notebook to a terminal.**

[Español](README.es.md)

Sumi-eMono
Designed by Keiko.
Copyright (c) 2026 kitasa-elburakku.
Font software licensed under SIL Open Font License 1.1.
Original project tools licensed under MIT.
Reserved Font Name: Sumi-eMono.

Sumi-eMono is an original monospaced typeface for programming, terminals and interfaces. Keiko drew it from Keiko's own handwriting. Every glyph was drawn for this project: no outline comes from another font.

This repository holds the sources, tools and tests that rebuild **Sumi-eMono 0.009**, the first public release, byte for byte from its UFO masters.

Repository: https://github.com/kitasael-burakku/Sumi-eMono

![Five weights](specimens/phase7/cinco-pesos.svg)

## Design

Each letter starts from a handwritten sample by the designer. The grid guides the drawing but is not traced: the shapes, terminals and proportions of the handwriting are kept and tuned to read well at terminal sizes.

- Rounded, slightly organic geometry: structured capitals and lowercase letters with a human stroke.
- Clean strokes and moderate contrast, for small sizes.
- Easily confused characters stay apart: `0 O o`, `1 I l L i`, `J j`, `5 S s`, `2 Z z`, `8 B`, `6 G`, `rn m`. The zero has a diagonal slash and the capital I has horizontal bars.
- The `~>` ligature, a wave with an arrowhead, is the signature of the family.

## Features

- Five static weights and one variable font (`wght` 300–700).
- 1009 Unicode characters and 1056 glyphs in every face, with the same glyph order and cmap in every face.
- 39 programming ligatures in `calt`, each keeping one cell per character.
- 17 combining marks with `mark`/`mkmk` positioning and `ccmp` compositions, so NFC and NFD text draw alike.
- Box drawing, block elements and Braille patterns that fill the cell.
- Fixed metrics: UPM 1000 and a 600-unit advance for every ordinary character. Combining marks have zero advance, and each ligature is as wide as its sequence. x-height 470, cap height 630, typographic ascender 790 and descender −240, no extra line gap (`USE_TYPO_METRICS`).
- No italic or oblique.

## Weights

| Style | `wght` | Static file |
|---|---:|---|
| Light | 300 | `Sumi-eMono-Light.ttf` |
| Regular | 400 | `Sumi-eMono-Regular.ttf` |
| Medium | 500 | `Sumi-eMono-Medium.ttf` |
| SemiBold | 600 | `Sumi-eMono-SemiBold.ttf` |
| Bold | 700 | `Sumi-eMono-Bold.ttf` |

`Sumi-eMono-Variable.ttf` has a continuous `wght` axis from 300 to 700, with 400 as the default and the same five named instances.

![Weight axis](specimens/phase7/eje-wght.svg)

## Ligatures

The 39 ligatures are in `calt` and on by default. Each one keeps one cell per character, so the text you copy, search or edit is unchanged:

```
~> <~ <~> ~~> <~~ <~~> ~>> <<~ ~~>> <<~~
-> <- --> <-- ---> <--- <-> <-->
=> ==> ===> <== <=== <=> <==>
|-> <-| |=> <=| >= <= != !==
|> <| ||> <|| ... ::
```

64 other sequences are deliberately kept apart, among them `==`, `===`, `&&`, `||`, `++`, `//` and `<!--`. To turn the ligatures off, disable `calt` in your application. In Kitty, use `disable_ligatures always`, or `disable_ligatures cursor` to break them only under the cursor.

![Ligature catalogue](specimens/phase4/catalogo.svg)

## Unicode coverage

These blocks are complete:

- Basic Latin
- Latin-1 Supplement
- Latin Extended-A
- Box Drawing
- Block Elements
- Braille Patterns

There is also partial coverage of:

- monotonic Greek and technical Greek symbols;
- 17 combining marks;
- general punctuation;
- superscripts and subscripts;
- currency symbols;
- arrows;
- mathematical operators;
- geometric shapes;
- dingbats used in interfaces.

The font has no `MATH` table, no polytonic Greek and no other scripts. The full list, block by block, is in [docs/FASE-7-COBERTURA.md](docs/FASE-7-COBERTURA.md) (in Spanish).

![Coverage by block](specimens/phase7/cobertura.svg)

The specimens are drawn from the compiled font, as outlines. Their labels are in Spanish, and they name the 0.007 build (0.005 for the ligature catalogue) they were rendered from. Sumi-eMono 0.009 has exactly the same outlines, metrics, features and repertoire as 0.007. Only the names, the version and the licence records changed.

## Installation

Install **one** form only: either the five static faces **or** the variable font. If both are installed, applications see duplicate faces with the same name. Do not keep the historical **Sumi eMono 0.007** (with a space) installed together with **Sumi-eMono 0.009**, because the two share their PostScript names.

Release `v0.009` of this repository ([Releases](https://github.com/kitasael-burakku/Sumi-eMono/releases)) provides:

| File | Contents |
|---|---|
| `Sumi-eMono-0.009-static.zip` | Five static TTFs, licences, FONTLOG, installer, README in English and Spanish, configuration examples |
| `Sumi-eMono-0.009-variable.zip` | The variable TTF and the same documents |
| `SHA256SUMS` | SHA-256 of the two ZIPs |

The source code of the release is the repository at tag `v0.009`. `make dist` rebuilds both ZIPs, byte for byte, from a build (see [Building from source](#building-from-source)). No binary packages are distributed.

### Linux, for one user, without root

```sh
sha256sum -c SHA256SUMS --ignore-missing
unzip Sumi-eMono-0.009-static.zip
cd Sumi-eMono-0.009-static
sh install.sh install --dry-run   # shows what it would do, changes nothing
sh install.sh install             # copies to ~/.local/share/fonts/sumi-emono-static/ and runs fc-cache
sh install.sh status
fc-list 'Sumi\-eMono' family style
```

For the variable font, do the same with `Sumi-eMono-0.009-variable.zip`. It installs into `~/.local/share/fonts/sumi-emono-variable/`. The installer:

- checks `SHA256SUMS`;
- keeps a manifest with the hash of each file;
- never overwrites files it did not install;
- refuses to install the static and the variable fonts together.

If it finds a historical "Sumi eMono" installed by hand, it warns you and leaves those files alone.

Uninstall:

```sh
sh install.sh uninstall sumi-emono-static   # or: sumi-emono-variable
```

It removes only the files in its manifest whose hash has not changed.

### Arch Linux

[packaging/arch/](packaging/arch/) has two PKGBUILDs, `ttf-sumi-emono` (static) and `ttf-sumi-emono-variable`. They are conflicting alternatives, with licences `OFL-1.1-RFN` and `MIT`. Neither is on the AUR, and no binary package is distributed. Their `source` is the matching ZIP of release `v0.009`, checked against `sha256sums`. To build from a ZIP you already have, put it next to the PKGBUILD or in `SRCDEST`.

Build the package in a clean chroot or an Arch virtual machine, for example with [devtools](https://gitlab.archlinux.org/archlinux/devtools):

```sh
cd packaging/arch/ttf-sumi-emono      # or ttf-sumi-emono-variable
pkgctl build                          # clean chroot (devtools); or: makepkg
sudo pacman -U ttf-sumi-emono-0.009-1-any.pkg.tar.zst
sudo pacman -R ttf-sumi-emono         # uninstall
```

### Other systems

Only Linux has been tested. Windows and macOS are **not tested**, and no compatibility with them is claimed.

## Configuration

Kitty (`kitty.conf`):

```conf
font_family      family="Sumi-eMono" style="Regular"
bold_font        family="Sumi-eMono" style="Bold"
italic_font      family="Sumi-eMono" style="Regular"
bold_italic_font family="Sumi-eMono" style="Bold"
```

With the variable font, use `family="Sumi-eMono" wght=400`, or any weight from 300 to 700. In Qt/QML, use `font.family: "Sumi-eMono"`.

**Fontconfig patterns.** In Fontconfig's pattern syntax (`fc-match`, `fc-list` and programs that read a pattern as text), a hyphen starts a size list, so `Sumi-eMono` is read as the family "Sumi". Write `Sumi\-eMono` or `:family=Sumi-eMono` instead. In Fontconfig XML, Kitty, Qt, Pango and CSS, the name is written as is.

More examples are in [docs/publico/examples/](docs/publico/examples/): Kitty, Fontconfig and QML.

## Building from source

Dependencies:

- Python 3.14. The coverage tests pin Unicode 16.0.0, the version of Python 3.14's `unicodedata`.
- GNU Make, `sha256sum` and `find`.
- The Python packages pinned in `requirements.txt`, installed in a virtual environment: fontTools 4.69.1, uharfbuzz 0.57.0, Pillow 13.0.0, skia-pathops 0.9.2 and numpy 2.5.5.
- Optionally, `hb-shape` (HarfBuzz utilities) for `make shape-check`.

```sh
git clone https://github.com/kitasael-burakku/Sumi-eMono.git
cd Sumi-eMono
git checkout v0.009
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make PYTHON=.venv/bin/python fonts    # build/0.009/{static,variable}/
make PYTHON=.venv/bin/python test     # release checks and the phase 7 suite
make shape-check                      # optional, needs hb-shape (HarfBuzz utilities)
make PYTHON=.venv/bin/python dist     # release ZIPs and SHA256SUMS in dist/v0.009/
make clean
```

`make fonts` runs the whole chain and checks every step against a pinned SHA-256 manifest:

1. the cubic Regular master gives the 0.005 reference;
2. the three 0.006 masters;
3. the three 0.007 masters in `sources/phase7/`, which give five static faces and the variable font;
4. 0.007, which changes only the `name` table;
5. 0.009, which changes only the `name` table and `head.fontRevision`.

The six TTFs in `build/0.009/` are identical, byte for byte, to the official release listed in [build/0.009/SHA256SUMS](build/0.009/SHA256SUMS). Everything is written to `build/`. Nothing is installed.

`make test` rebuilds the 0.006 faces the phase 7 suite compares against. It then checks:

- the 0.009 bytes and their reproduction from 0.007;
- the tables and name records;
- the suite on `build/0.009`:
  - the 10 609-pair ligature conflict matrix;
  - the 81-position weight sweep;
  - NFC and NFD;
  - marks, geometry and overlays.

Seven tests are reported as **skipped**. They are not counted as passed:

| Skipped test | Reason |
|---|---|
| `BaselineTests.test_experimental_paths_only` | Checks the paths of the experimental build. Replaced by `ReleaseTests`, which check the official files |
| `MetricsTests.test_protected_metrics_and_metadata` | Checks the 0.007 experimental names. Replaced by `ReleaseTests.test_tables_and_names` |
| `InterpolationTests.test_reproducible_sources_and_binaries` | Checks the experimental build against its sources. Replaced by `ReleaseTests` and by the pinned manifests of `make fonts` |
| `CorrectionTests` (4 tests on ď, 7K.1) | They compare against a frozen 7K development snapshot that is not distributed |

The test entry point is [tests/public/check_release_009.py](tests/public/check_release_009.py).

## Modifying the typeface

The editable sources are the three UFO masters (Light, Regular and Bold) and the designspace in `sources/phase7/`. The masters in `sources/masters/` and `sources/phase6/` are the earlier stages the build validates against.

After you edit `sources/phase7/`, `make experimental` compiles your version into `build/phase7/`. `make fonts` stops on purpose at the pinned manifest, because the result is no longer Sumi-eMono 0.009.

Under OFL 1.1, **a modified version may use the Reserved Font Name "Sumi-eMono" only with the explicit written permission of the corresponding Copyright Holder**. Without that permission, give it another family name before you distribute it. See [OFL.txt](OFL.txt) and [OFL-FAQ.txt](OFL-FAQ.txt).

## Repository layout

| Path | Contents |
|---|---|
| `sources/` | UFO masters and designspace files, plus the Unicode block data |
| `scripts/` | Compiler (`build_font.py`), build and release modules, and `package_release.py` (release ZIPs) |
| `tests/` | The phase 7 suite and the public release checks |
| `build/` | Pinned SHA-256 manifests only. Build outputs are not versioned |
| `packaging/` | Per-user installer, Arch PKGBUILDs and the official licence texts used to check the licence files |
| `docs/` | Coverage table and configuration examples |
| `specimens/` | Selected original specimens |

Folder names such as `phase6` and `phase7` refer to the development stages of the design. Internal notes and messages are partly in Spanish.

## Licences

| What | Licence |
|---|---|
| Font software: the TTFs, the UFO masters, the designspace files and FONTLOG | [SIL Open Font License 1.1](OFL.txt), Reserved Font Name **"Sumi-eMono"** |
| Typographic documentation and the selected original specimens | OFL 1.1, as part of the Font Software |
| Own tools: scripts, tests, Makefile, installer, PKGBUILDs, configuration examples, `requirements.txt`, `.gitignore` | [MIT](LICENSE-MIT.txt) |
| `sources/phase7/ucd/Blocks-16.0.0.txt`: Unicode Character Database 16.0.0 data, © Unicode, Inc., unchanged, used to check block coverage | [Unicode License v3](LICENSE-UNICODE.txt) (`Unicode-3.0`), not relicensed |
| `OFL-FAQ.txt`, `LICENSE-UNICODE.txt` and `packaging/licenses/upstream/` | Their holders' terms, unchanged |

[LICENSING.md](LICENSING.md) assigns a licence to every file in the repository and in the release ZIPs. The Reserved Font Name is a condition of the OFL. **It is not a registered trademark.** fontTools, uharfbuzz, Pillow, skia-pathops, numpy and the other external tools keep their own licences and are not included here.

## Attribution

- Design: **Keiko**.
- Copyright holder: **kitasa-elburakku**, 2026.
- Version history: [FONTLOG.txt](FONTLOG.txt).

Releases before 0.009 were named "Sumi eMono", with a space. They are not distributed here and do not receive the licence retroactively.

## Known limitations

- **Tested platforms.** Only Linux has been validated: Fontconfig, FreeType, HarfBuzz, Pango, Kitty 0.51, Qt 6.12 and headless Chromium 159. Windows (GDI and DirectWrite), macOS, GTK in a real session, other terminals and editors, and browsers outside headless mode are untested.
- **No italic.** Sumi-eMono has no italic or oblique of its own. Qt, Chromium and Pango slant the upright synthetically. With `italic_font auto`, Kitty shows the upright Medium.
- **No CJK characters.** Chinese, Japanese and Korean text is drawn by a fallback font that the system chooses. In a test with Fontconfig and Pango, that was Noto Sans Mono CJK. How those characters line up with the 600-unit cell depends on the application and the fallback font, and it has not been tested in terminals.
- **Kitty** draws box-drawing, block and Braille characters itself.
- **Accents above the ascender.** The circumflex on some capitals and on `ĥ` (for example Â, Ĉ, Ĝ, Ĥ, ĥ) rises up to 13 units above the typographic ascender. The tested engines do not clip it.
- **Fontconfig patterns.** `Sumi-eMono` must be escaped in pattern syntax (see [Configuration](#configuration)). Programs that read a pattern as text have not been tested.
- **Shared PostScript names with 0.007.** Do not install the historical Sumi eMono 0.007 together with 0.009. With both installed, a Kitty configuration by PostScript name mixed files from the two versions. By family name, it did not.
- **Name records.** The static Regular and the variable font share name IDs 1 and 2. If both are installed, the choice between them is ambiguous.
- **Windows metadata.** `ulCodePageRange` is 0. Light, Medium and SemiBold lack the `fsSelection` REGULAR bit, and `achVendID` is `????`. No effect has been observed on Linux. These fields are deliberately unchanged in 0.009.
- **Empty name records.** The trademark, manufacturer and URL records (IDs 7, 8, 11 and 12) are empty on purpose.
- **Licence location.** The UFO masters do not carry the licence in `fontinfo.plist`. Writing it there would change the pinned build chain. The licence applies through `OFL.txt` and `LICENSING.md`.
