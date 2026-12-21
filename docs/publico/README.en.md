# Sumi-eMono 0.010

**From a notebook to a terminal.**

Sumi-eMono
Designed by Keiko.
Copyright (c) 2026 kitasa-elburakku.
Font software licensed under SIL Open Font License 1.1.
Original project tools licensed under MIT.
Reserved Font Name: Sumi-eMono.

[Español](LEEME.md)

Sumi-eMono is an original monospaced typeface for programming, terminals and interfaces. Keiko drew it from Keiko's own handwriting.

- Two families: **Sumi-eMono**, with 77 programming ligatures in `calt`, each keeping one cell per character, and **Sumi-eMono NL**, the same drawing without programming ligatures.
- Five static weights per family: Light 300, Regular 400, Medium 500, SemiBold 600 and Bold 700.
- One variable font per family, with a `wght` axis from 300 to 700 (default 400).
- 1027 Unicode characters per face; 1110 glyphs in Sumi-eMono and 1032 in Sumi-eMono NL.
- 17 combining marks.
- Optional features: dotted zero (`cv01` or `zero`), `case`, `sups`, `subs`, `sinf` and `frac`.
- A 600-unit cell on a 1000-unit em.
- No italic.

Project, source code and documentation: https://github.com/kitasael-burakku/Sumi-eMono. The source code of this release is the repository at tag `v0.010`, also published as `Sumi-eMono-0.010-source.zip`. To reproduce it, run `git clone https://github.com/kitasael-burakku/Sumi-eMono.git`, `cd Sumi-eMono` and `git checkout v0.010`, then follow the build section of the repository README with Python 3.14 (`python3.14 -m venv .venv`).

## This package

Release 0.010 has five font packages:

- `Sumi-eMono-0.010-static.zip`: the five static faces of Sumi-eMono.
- `Sumi-eMono-0.010-variable.zip`: the variable font of Sumi-eMono.
- `Sumi-eMonoNL-0.010-static.zip`: the five static faces of Sumi-eMono NL.
- `Sumi-eMonoNL-0.010-variable.zip`: the variable font of Sumi-eMono NL.
- `Sumi-eMono-0.010-web.zip`: the twelve WOFF2 files of both families, for the web.

For each family, install one form only: the static faces or the variable font, not both. The two families can be installed together. Every package contains:

| File | Contents |
|---|---|
| `fonts/` | The TTF files (WOFF2 in the web package) |
| `SHA256SUMS` | SHA-256 of the font files |
| `install.sh` | Per-user installer for Linux (not in the web package) |
| `examples/` | Configuration examples for Kitty, Fontconfig, QML and CSS (only CSS in the web package) |
| `OFL.txt`, `OFL-FAQ.txt` | Licence of the fonts and its official FAQ |
| `LICENSE-MIT.txt` | Licence of the installer and the examples |
| `LICENSING.md` | Which licence covers each file |
| `FONTLOG.txt` | Font information and version history |
| `README.md`, `LEEME.md` | This document, in English and Spanish |

## Installing on Linux, for one user, without root

```sh
cd Sumi-eMono-0.010-static        # or the folder of another font package
sha256sum -c SHA256SUMS
sh install.sh install --dry-run   # shows what it would do, changes nothing
sh install.sh install             # copies to ~/.local/share/fonts/sumi-emono-static/ and runs fc-cache
sh install.sh status
fc-list 'Sumi\-eMono' family style
```

The other font packages install into `~/.local/share/fonts/sumi-emono-variable/`, `sumi-emono-nl-static/` or `sumi-emono-nl-variable/`. The installer:

- checks `SHA256SUMS`;
- keeps a manifest with the hash of each file;
- never overwrites files it did not install;
- refuses to install the static and the variable fonts of one family together;
- updates in place a 0.009 that it installed itself, unless you changed its files.

Uninstall:

```sh
sh install.sh uninstall sumi-emono-static   # or: sumi-emono-variable, sumi-emono-nl-static, sumi-emono-nl-variable
```

It removes only the files in its manifest whose hash has not changed.

**Earlier versions.** Keep only one version of Sumi-eMono installed: 0.010, 0.009 and the historical "Sumi eMono" 0.007 (with a space) share their PostScript names. If the installer finds a historical copy installed by hand, it warns you and leaves it alone. Remove it yourself after checking `sh install.sh status`, which lists it as `ajena` (foreign).

**Arch Linux.** The repository has PKGBUILDs for `ttf-sumi-emono`, `ttf-sumi-emono-variable`, `ttf-sumi-emono-nl` and `ttf-sumi-emono-nl-variable` in `packaging/arch/`. Build them yourself, preferably in a clean chroot. No binary package is distributed, and they are not on the AUR.

**Web.** Serve the WOFF2 files of `Sumi-eMono-0.010-web.zip` and declare them with `@font-face`, as in `examples/sumi-emono.css`.

**Other systems.** Only Linux has been tested. Windows and macOS have **not** been tested.

## Configuration

Kitty:

```conf
font_family      family="Sumi-eMono" style="Regular"
bold_font        family="Sumi-eMono" style="Bold"
italic_font      family="Sumi-eMono" style="Regular"
bold_italic_font family="Sumi-eMono" style="Bold"
```

With the variable font, use `family="Sumi-eMono" wght=400`, or any weight from 300 to 700. For the edition without ligatures, write `family="Sumi-eMono NL"`. In Qt/QML, use `font.family: "Sumi-eMono"`. To turn the ligatures off, disable `calt` or use Sumi-eMono NL. In Kitty, use `disable_ligatures always`. For the dotted zero, enable `cv01` (in Kitty, `font_features Sumi-eMono-Regular +cv01`; in CSS, `font-feature-settings: "cv01" 1`).

**Fontconfig patterns.** In Fontconfig's pattern syntax (`fc-match`, `fc-list` and programs that read a pattern as text), a hyphen starts a size list, so `Sumi-eMono` is read as the family "Sumi". Write `Sumi\-eMono` or `:family=Sumi-eMono` instead. In Fontconfig XML, Kitty, Qt, Pango and CSS, the name is written as is.

## Known limitations

- **No italic.** Applications that ask for italic slant the upright synthetically (observed in Qt, Chromium and Pango) or show an upright face (Kitty with `italic_font auto` shows Medium).
- **No hinting.** The fonts carry no TrueType instructions.
- **No CJK characters.** Chinese, Japanese and Korean text is drawn by a fallback font that your system chooses. In a test with Fontconfig and Pango, that was Noto Sans Mono CJK. How those characters line up with the 600-unit cell depends on the application and the fallback font, and has not been tested in terminals.
- **Tested platforms.** Only Linux has been validated: Fontconfig, FreeType, HarfBuzz, Kitty 0.51, Qt 6.12, FontForge and headless Chromium 159, plus a review by hand in Kitty and Neovim. Windows, macOS, GTK in a real session, other terminals and editors, and browsers outside headless mode are untested.
- **Drawing.** `0` and `O` are a little less distinct than in 0.009 (the dotted zero is available). The dots of `...` and `::` are faint at 9–9.25 pt, and `ẞ` looks like `ß` at terminal sizes.
- **Accents above the ascender.** The circumflex of Â, Ĉ, Ĝ and ĥ rises up to 13 units above the ascender. The tested engines do not clip it.
- **Name records.** In each family, the static Regular and the variable font share their family and style names. Install only one form.

## Licence

The fonts, FONTLOG and this documentation are licensed under the **SIL Open Font License 1.1** (`OFL.txt`), with the Reserved Font Name **"Sumi-eMono"**. The Reserved Font Name is a condition of the OFL, **not a registered trademark**: under OFL 1.1, a modified version may use it only with the explicit written permission of the corresponding Copyright Holder. The installer and the configuration examples are licensed under the **MIT License** (`LICENSE-MIT.txt`). `LICENSING.md` lists the files each licence covers.
