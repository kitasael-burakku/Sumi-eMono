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

This repository holds the sources, tools and tests that rebuild **Sumi-eMono 0.010** byte for byte from its UFO masters: the families **Sumi-eMono** and **Sumi-eMono NL**, as TTF and WOFF2. Release 0.009, the first public one, remains available at tag `v0.009`.

Repository: https://github.com/kitasael-burakku/Sumi-eMono

![Five weights](specimens/phase7/cinco-pesos.svg)

## Design

Each letter starts from a handwritten sample by the designer. The grid guides the drawing but is not traced: the shapes, terminals and proportions of the handwriting are kept and tuned to read well at terminal sizes.

- Rounded, slightly organic geometry: structured capitals and lowercase letters with a human stroke.
- Clean strokes and moderate contrast, for small sizes.
- Easily confused characters stay apart: `0 O o`, `1 I l L i`, `J j`, `5 S s`, `2 Z z`, `8 B`, `6 G`, `rn m`, `0 Ø ø ∅`. The zero keeps its handwritten oval with a diagonal inside it, and a dotted zero is available as an option. The capital I has horizontal bars.
- The `~>` ligature, a wave with an arrowhead, is the signature of the family.

## Families

| | **Sumi-eMono** | **Sumi-eMono NL** |
|---|---|---|
| Programming ligatures | 77, on by default | none |
| Unicode characters | 1027 | 1027 |
| Glyphs per face | 1110 | 1032 |
| Files | `Sumi-eMono-*.ttf`, `Sumi-eMono-*.woff2` | `Sumi-eMonoNL-*.ttf`, `Sumi-eMonoNL-*.woff2` |

**Sumi-eMono NL** has the same drawing, metrics, Unicode composition and optional features, without the programming ligatures. The two families have different names and can be installed together.

## Features

- Five static weights and one variable font (`wght` 300–700) per family, as TTF, and as WOFF2 for the web.
- 1027 Unicode characters in every face, with the same glyph order and cmap in every face of a family.
- 77 programming ligatures in `calt` (Sumi-eMono), each keeping one cell per character.
- 17 combining marks with `mark`/`mkmk` positioning and `ccmp` compositions, so NFC and NFD text draw alike.
- Optional features: `cv01` and `zero` (dotted zero), `case`, `sups`, `subs`, `sinf` and `frac`.
- Box drawing, block elements and Braille patterns that fill the cell.
- Fixed metrics: UPM 1000 and a 600-unit advance for every ordinary character. Combining marks have zero advance, and each ligature is as wide as its sequence. x-height 470, cap height 630, typographic ascender 790 and descender −240, no extra line gap (`USE_TYPO_METRICS`).
- No italic or oblique.

## What changed in 0.010

![New and redrawn glyphs](specimens/0.010/cambios.svg)

- **Zero:** the handwritten oval is kept and its diagonal now stays inside it, so `0`, `Ø`, `ø` and `∅` are easier to tell apart. A dotted zero is available with `cv01` or `zero`.
- **`∅`** redrawn, distinct from `Ø`, `ø` and `0` at terminal sizes.
- **`<=>`** and **`|>`, `<|`, `||>`, `<||`** redrawn.
- **38 longer arrows and waves:** from `---->` to `<------>`, from `====>` to `<=======` and from `~~~>` to `<~~~~~~>`, up to eight cells. Nine signs or more stay apart.
- **Neighbouring punctuation:** a `.`, `:`, `?` or `$` next to an arrow no longer stops it from joining (`x.->y`, `$a?->b`, PHP's nullsafe `?->`, `--->.`). The sign keeps its own cell and glyph.
- **18 new characters:** `Ș ș Ț ț ẞ ₴ ₱ ―` and the keyboard and terminal symbols `␣ ⌃ ⇧ ⌫ ⌦ ⏎ ⎋ ⏻ ⌘ ⌥`.
- **New features:** `case` (`¡ ¿` raised to capital height), `sups`, `subs`, `sinf`, `frac`, `zero` and `cv01`.
- **New editions:** Sumi-eMono NL, and WOFF2 files of both families.
- Five old alternate glyphs with no visible difference were removed.

The other glyphs, the metrics and the 39 ligatures of 0.009 are unchanged. Keiko approved 0.010 after reviewing it in Kitty and Neovim.

## Weights

| Style | `wght` | Sumi-eMono | Sumi-eMono NL |
|---|---:|---|---|
| Light | 300 | `Sumi-eMono-Light.ttf` | `Sumi-eMonoNL-Light.ttf` |
| Regular | 400 | `Sumi-eMono-Regular.ttf` | `Sumi-eMonoNL-Regular.ttf` |
| Medium | 500 | `Sumi-eMono-Medium.ttf` | `Sumi-eMonoNL-Medium.ttf` |
| SemiBold | 600 | `Sumi-eMono-SemiBold.ttf` | `Sumi-eMonoNL-SemiBold.ttf` |
| Bold | 700 | `Sumi-eMono-Bold.ttf` | `Sumi-eMonoNL-Bold.ttf` |

`Sumi-eMono-Variable.ttf` and `Sumi-eMonoNL-Variable.ttf` have a continuous `wght` axis from 300 to 700, with 400 as the default and the same five named instances. Every file also exists as `.woff2`.

![Weight axis](specimens/phase7/eje-wght.svg)

## Ligatures

The 77 ligatures of Sumi-eMono are in `calt` and on by default. Each one keeps one cell per character, so the text you copy, search or edit is unchanged:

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

64 other sequences are deliberately kept apart, among them `==`, `===`, `&&`, `||`, `++`, `//` and `<!--`. To turn the ligatures off, disable `calt` in your application or use Sumi-eMono NL. In Kitty, use `disable_ligatures always`, or `disable_ligatures cursor` to break them only under the cursor.

![The 77 ligatures, in Sumi-eMono and in Sumi-eMono NL](specimens/0.010/ligaduras.svg)

## Optional features

| Feature | Effect |
|---|---|
| `cv01`, `zero` | Dotted zero |
| `case` | `¡` and `¿` raised to capital height |
| `sups`, `subs`, `sinf` | Superscript and subscript digits |
| `frac` | Fractions such as `1/2` |

## Unicode coverage

These blocks are complete:

- Basic Latin
- Latin-1 Supplement
- Latin Extended-A
- Box Drawing
- Block Elements
- Braille Patterns

There is also partial coverage of:

- Romanian `Ș ș Ț ț` with comma below, and the capital sharp s `ẞ`;
- monotonic Greek and technical Greek symbols;
- 17 combining marks;
- general punctuation;
- superscripts and subscripts;
- currency symbols, including `₴` and `₱`;
- arrows;
- mathematical operators;
- geometric shapes;
- dingbats and keyboard and terminal symbols used in interfaces (`⌘ ⌥ ⌃ ⇧ ⏎ ⎋ ⌫ ⌦ ␣ ⏻`).

The font has no `MATH` table, no polytonic Greek and no other scripts. The block-by-block list of the 1009 characters of 0.009 is in [docs/FASE-7-COBERTURA.md](docs/FASE-7-COBERTURA.md) (in Spanish). 0.010 adds the 18 characters listed in [What changed in 0.010](#what-changed-in-0010).

![Coverage by block](specimens/phase7/cobertura.svg)

The specimens are drawn from the compiled fonts, as outlines, and their labels are in Spanish. `specimens/0.010/` shows 0.010 (`make specimens` redraws it). The others name the build they were rendered from: 0.007 in `specimens/phase7/`, and 0.005 in the ligature catalogue of `specimens/phase4/`, which shows the original 39 ligatures. Their glyphs are unchanged in 0.010, except those listed in [What changed in 0.010](#what-changed-in-0010).

## Installation

For each family, install **one** form only: either the five static faces **or** the variable font. If both are installed, applications see duplicate faces with the same name. Sumi-eMono and Sumi-eMono NL can be installed together. Keep only one version of Sumi-eMono installed (not 0.009 and 0.010 together, nor the historical **Sumi eMono 0.007**, with a space), because they share their PostScript names.

Release `v0.010` of this repository ([Releases](https://github.com/kitasael-burakku/Sumi-eMono/releases)) provides:

| File | Contents |
|---|---|
| `Sumi-eMono-0.010-static.zip` | Sumi-eMono: five static TTFs, licences, FONTLOG, installer, README in English and Spanish, configuration examples |
| `Sumi-eMono-0.010-variable.zip` | Sumi-eMono: the variable TTF and the same documents |
| `Sumi-eMonoNL-0.010-static.zip` | Sumi-eMono NL: five static TTFs and the same documents |
| `Sumi-eMonoNL-0.010-variable.zip` | Sumi-eMono NL: the variable TTF and the same documents |
| `Sumi-eMono-0.010-web.zip` | The twelve WOFF2 files of both families, licences, FONTLOG, README and a CSS example |
| `Sumi-eMono-0.010-source.zip` | This repository at tag `v0.010`: masters, tools, tests and documentation |
| `SHA256SUMS` | SHA-256 of the six ZIPs |

The source code of the release is the repository at tag `v0.010`. `make dist` rebuilds the six ZIPs, byte for byte, from a build (see [Building from source](#building-from-source)). No binary packages are distributed.

### Linux, for one user, without root

```sh
sha256sum -c SHA256SUMS --ignore-missing
unzip Sumi-eMono-0.010-static.zip
cd Sumi-eMono-0.010-static
sh install.sh install --dry-run   # shows what it would do, changes nothing
sh install.sh install             # copies to ~/.local/share/fonts/sumi-emono-static/ and runs fc-cache
sh install.sh status
fc-list 'Sumi\-eMono' family style
```

The other font packages work the same way. They install into `~/.local/share/fonts/sumi-emono-variable/`, `sumi-emono-nl-static/` or `sumi-emono-nl-variable/`. The installer:

- checks `SHA256SUMS`;
- keeps a manifest with the hash of each file;
- never overwrites files it did not install;
- refuses to install the static and the variable fonts of one family together;
- updates in place a 0.009 that it installed itself, unless you changed its files.

If it finds a historical "Sumi eMono" installed by hand, it warns you and leaves those files alone.

Uninstall:

```sh
sh install.sh uninstall sumi-emono-static   # or: sumi-emono-variable, sumi-emono-nl-static, sumi-emono-nl-variable
```

It removes only the files in its manifest whose hash has not changed.

### Arch Linux

[packaging/arch/](packaging/arch/) has four PKGBUILDs: `ttf-sumi-emono` (static) and `ttf-sumi-emono-variable` for Sumi-eMono, and `ttf-sumi-emono-nl` and `ttf-sumi-emono-nl-variable` for Sumi-eMono NL. The static and the variable package of each family are conflicting alternatives, and the two families can be installed together. Their licences are `OFL-1.1-RFN` and `MIT`. None is on the AUR, and no binary package is distributed. Their `source` is the matching ZIP of release `v0.010`, checked against `sha256sums`. To build from a ZIP you already have, put it next to the PKGBUILD or in `SRCDEST`.

Build the package in a clean chroot or an Arch virtual machine, for example with [devtools](https://gitlab.archlinux.org/archlinux/devtools):

```sh
cd packaging/arch/ttf-sumi-emono      # or ttf-sumi-emono-variable, ttf-sumi-emono-nl, ttf-sumi-emono-nl-variable
pkgctl build                          # clean chroot (devtools); or: makepkg
sudo pacman -U ttf-sumi-emono-0.010-1-any.pkg.tar.zst
sudo pacman -R ttf-sumi-emono         # uninstall
```

A `ttf-sumi-emono` 0.009 built from the `v0.009` PKGBUILD is updated by `pacman -U` with the 0.010 package.

### Web

`Sumi-eMono-0.010-web.zip` has the WOFF2 files in `fonts/` and a CSS example in `examples/sumi-emono.css`. Adjust the `url()` paths to where you serve the files:

```css
@font-face {
  font-family: "Sumi-eMono";
  src: url("fonts/Sumi-eMono-Variable.woff2") format("woff2");
  font-weight: 300 700;
  font-display: swap;
}
code, pre { font-family: "Sumi-eMono", ui-monospace, monospace; }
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
# font_features Sumi-eMono-Regular +cv01   # dotted zero
```

With the variable font, use `family="Sumi-eMono" wght=400`, or any weight from 300 to 700. For the edition without ligatures, write `family="Sumi-eMono NL"`. In Qt/QML, use `font.family: "Sumi-eMono"`. In CSS, `font-feature-settings: "cv01" 1` gives the dotted zero.

**Fontconfig patterns.** In Fontconfig's pattern syntax (`fc-match`, `fc-list` and programs that read a pattern as text), a hyphen starts a size list, so `Sumi-eMono` is read as the family "Sumi". Write `Sumi\-eMono` or `:family=Sumi-eMono` instead. In Fontconfig XML, Kitty, Qt, Pango and CSS, the name is written as is.

More examples are in [docs/publico/examples/](docs/publico/examples/): Kitty, Fontconfig, QML and CSS.

## Building from source

Dependencies:

- Python 3.14. The coverage tests pin Unicode 16.0.0, the version of Python 3.14's `unicodedata`.
- GNU Make, `sha256sum` and `find`.
- The Python packages pinned in `requirements.txt`, installed in a virtual environment: fontTools 4.69.1, uharfbuzz 0.57.0, Pillow 13.0.0, skia-pathops 0.9.2, numpy 2.5.5, brotli 1.2.1 (WOFF2) and freetype-py 2.5.1 (rasterisation in the tests).
- Optionally, `hb-shape` (HarfBuzz utilities) for `make shape-check`.

```sh
git clone https://github.com/kitasael-burakku/Sumi-eMono.git
cd Sumi-eMono
git checkout v0.010
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make PYTHON=.venv/bin/python fonts      # build/0.010/: static/, variable/, nl/ and web/
make PYTHON=.venv/bin/python test       # release checks and the phase 7 and phase 10 suites
make shape-check                        # optional, needs hb-shape (HarfBuzz utilities)
make PYTHON=.venv/bin/python specimens  # optional: redraws specimens/0.010/
make PYTHON=.venv/bin/python dist       # the six release ZIPs and SHA256SUMS in dist/v0.010/
make clean
```

`make fonts` runs the whole chain and checks every step against a pinned SHA-256 manifest:

1. the cubic Regular master gives the 0.005 reference;
2. the three 0.006 masters;
3. the three 0.007 masters in `sources/phase7/`, which give five static faces and the variable font;
4. 0.007, which changes only the `name` table;
5. 0.009, which changes only the `name` table and `head.fontRevision`;
6. the three 0.010 masters in `sources/phase10/`, checked against their generator in `scripts/phase10/`, which give Sumi-eMono, Sumi-eMono NL and the WOFF2 files;
7. the approved 0.010 candidate, whose manifest digest is pinned;
8. 0.010, which changes only the `name` table.

The 24 files in `build/0.010/` (12 TTF and 12 WOFF2) are identical, byte for byte, to the official release listed in [build/0.010/SHA256SUMS](build/0.010/SHA256SUMS). Everything is written to `build/`. Nothing is installed.

`make test` rebuilds the 0.006 faces the phase 7 suite compares against. It then checks:

- the 0.009 stage, as in release `v0.009`: its bytes, tables and name records, and the phase 7 suite (the 10 609-pair conflict matrix, the 81-position weight sweep, NFC and NFD, marks, geometry and overlays);
- the 0.010 bytes and their reproduction from the approved candidate;
- the tables and name records of both families, and their metrics against 0.009;
- the WOFF2 files, which decompress to the official TTFs without loss;
- the phase 10 suite on `build/0.010`: the 77 ligatures and the 19 881-pair conflict matrix, the zero and `∅`, the new characters and features, the weight sweep and the NL edition.

Ten tests are reported as **skipped**. They are not counted as passed:

| Skipped test | Reason |
|---|---|
| `BaselineTests.test_experimental_paths_only` (phase 7) | Checks the paths of the experimental build. Replaced by `ReleaseTests`, which check the official files |
| `MetricsTests.test_protected_metrics_and_metadata` (phase 7) | Checks the 0.007 experimental names. Replaced by `ReleaseTests.test_tables_and_names` |
| `InterpolationTests.test_reproducible_sources_and_binaries` (phase 7) | Checks the experimental build against its sources. Replaced by `ReleaseTests` and by the pinned manifests of `make fonts` |
| `CorrectionTests` (4 tests on ď, 7K.1, phase 7) | They compare against a frozen 7K development snapshot that is not distributed |
| `Sources.test_experimental_output_only` (phase 10) | Checks the paths and names of the experimental build. Replaced by `ReleaseTests` in `check_release_010.py` |
| `Editions.test_woff2_round_trip` (phase 10) | Reads the browser report of the experimental build. Replaced by `ReleaseTests.test_web` |
| `Editions.test_nerd_variant_keeps_the_original_and_the_icons` (phase 10) | Checks the Nerd Font Mono variant, which is not part of this repository |

The test entry points are [tests/public/check_release_010.py](tests/public/check_release_010.py) and [tests/public/check_release_009.py](tests/public/check_release_009.py).

## Modifying the typeface

The editable sources of 0.010 are the three UFO masters (Light, Regular and Bold) and the designspace in `sources/phase10/`. `scripts/phase10/extend.py` generated them from the masters of `sources/phase7/` and the drawing modules of `scripts/phase10/`, and `make fonts` checks that they still match. The masters in `sources/masters/`, `sources/phase6/` and `sources/phase7/` are the earlier stages the build validates against.

After you edit `sources/phase10/`, `make experimental` compiles your version into `build/phase10/` (Sumi-eMono NL in `build/phase10/nl/`). That build still checks that the glyphs carried over from 0.009 keep their outlines, so changing them also means adjusting the checks in `scripts/phase10/`. `make fonts` stops on purpose at the pinned manifests, because the result is no longer Sumi-eMono 0.010.

Under OFL 1.1, **a modified version may use the Reserved Font Name "Sumi-eMono" only with the explicit written permission of the corresponding Copyright Holder**. Without that permission, give it another family name before you distribute it. See [OFL.txt](OFL.txt) and [OFL-FAQ.txt](OFL-FAQ.txt).

## Repository layout

| Path | Contents |
|---|---|
| `sources/` | UFO masters and designspace files, plus the Unicode block data |
| `scripts/` | Compiler (`build_font.py`), build and release modules, `package_release.py` (release ZIPs) and `specimens_010.py` (0.010 specimens) |
| `tests/` | The phase 7 and phase 10 suites and the public release checks |
| `build/` | Pinned SHA-256 manifests only. Build outputs are not versioned |
| `packaging/` | Per-user installer, Arch PKGBUILDs and the official licence texts used to check the licence files |
| `docs/` | Coverage table, the README of the release packages and configuration examples |
| `specimens/` | Selected original specimens |

Folder names such as `phase6`, `phase7` and `phase10` refer to the development stages of the design. Internal notes and messages are partly in Spanish.

## Licences

| What | Licence |
|---|---|
| Font software: the TTF and WOFF2 files, the UFO masters, the designspace files and FONTLOG | [SIL Open Font License 1.1](OFL.txt), Reserved Font Name **"Sumi-eMono"** |
| Typographic documentation and the selected original specimens | OFL 1.1, as part of the Font Software |
| Own tools: scripts, tests, Makefile, installer, PKGBUILDs, configuration examples, `requirements.txt`, `.gitignore` | [MIT](LICENSE-MIT.txt) |
| `sources/phase7/ucd/Blocks-16.0.0.txt`: Unicode Character Database 16.0.0 data, © Unicode, Inc., unchanged, used to check block coverage | [Unicode License v3](LICENSE-UNICODE.txt) (`Unicode-3.0`), not relicensed |
| `OFL-FAQ.txt`, `LICENSE-UNICODE.txt` and `packaging/licenses/upstream/` | Their holders' terms, unchanged |

[LICENSING.md](LICENSING.md) assigns a licence to every file in the repository and in the release ZIPs. The Reserved Font Name is a condition of the OFL. **It is not a registered trademark.** fontTools, uharfbuzz, Pillow, skia-pathops, numpy, brotli, freetype-py and the other external tools keep their own licences and are not included here.

## Attribution

- Design: **Keiko**.
- Copyright holder: **kitasa-elburakku**, 2026.
- Version history: [FONTLOG.txt](FONTLOG.txt).

Releases before 0.009 were named "Sumi eMono", with a space. They are not distributed here and do not receive the licence retroactively.

## Known limitations

- **Tested platforms.** Only Linux has been validated. The automated checks of 0.010 covered Fontconfig, FreeType, HarfBuzz, Kitty 0.51, Qt 6.12 (offscreen), FontForge and headless Chromium 159, and Keiko reviewed it in Kitty and Neovim. Windows (GDI and DirectWrite), macOS, GTK in a real session, other terminals and editors, and browsers outside headless mode are untested.
- **No italic.** Sumi-eMono has no italic or oblique of its own. Qt, Chromium and Pango slant the upright synthetically. With `italic_font auto`, Kitty shows the upright Medium.
- **No hinting.** The fonts carry no TrueType instructions. Automatic hinting was evaluated and not adopted: it made the dots of `...` and `::` fainter at 9–9.25 pt, and the light hinting common on Linux ignores it.
- **No CJK characters.** Chinese, Japanese and Korean text is drawn by a fallback font that the system chooses. In a test with Fontconfig and Pango, that was Noto Sans Mono CJK. How those characters line up with the 600-unit cell depends on the application and the fallback font, and it has not been tested in terminals.
- **Drawing.** `0` and `O` are a little less distinct than in 0.009 (the dotted zero is available). The dots of `...` and `::` stay faint at 9–9.25 pt. `ẞ` looks like `ß` at terminal sizes. The triangle of `|>` and `<|` is small, and so are the counters of `₱` in Bold. The long waves stretch or compress their period by up to 13.5 %.
- **Kitty** draws box-drawing, block and Braille characters itself.
- **Accents above the ascender.** The circumflex of Â, Ĉ, Ĝ and ĥ rises up to 13 units above the typographic ascender. The tested engines do not clip it.
- **Fontconfig patterns.** `Sumi-eMono` must be escaped in pattern syntax (see [Configuration](#configuration)). Programs that read a pattern as text have not been tested.
- **Shared PostScript names.** The historical Sumi eMono 0.007, 0.009 and 0.010 share their PostScript names: keep only one of them installed. With 0.007 and 0.009 installed together, a Kitty configuration by PostScript name mixed files from the two versions. By family name, it did not.
- **Name records.** In each family, the static Regular and the variable font share name IDs 1 and 2. If both are installed, the choice between them is ambiguous.
- **Windows metadata.** `ulCodePageRange` is 0. Light, Medium and SemiBold lack the `fsSelection` REGULAR bit, and `achVendID` is `????`. No effect has been observed on Linux. These fields are deliberately unchanged since 0.009.
- **Empty name records.** The trademark, manufacturer and URL records (IDs 7, 8, 11 and 12) are empty on purpose.
- **Licence location.** The UFO masters do not carry the licence in `fontinfo.plist`. Writing it there would change the pinned build chain. The licence applies through `OFL.txt` and `LICENSING.md`.
