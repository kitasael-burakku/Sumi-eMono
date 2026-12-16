# Sumi-eMono 0.009

**From a notebook to a terminal.**

Sumi-eMono
Designed by Keiko.
Copyright (c) 2026 kitasa-elburakku.
Font software licensed under SIL Open Font License 1.1.
Original project tools licensed under MIT.
Reserved Font Name: Sumi-eMono.

[Español](LEEME.md)

Sumi-eMono is an original monospaced typeface for programming, terminals and interfaces. Keiko drew it from Keiko's own handwriting.

- Five static weights: Light 300, Regular 400, Medium 500, SemiBold 600 and Bold 700.
- One variable font with a `wght` axis from 300 to 700 (default 400).
- 1009 Unicode characters and 1056 glyphs per face.
- 39 programming ligatures in `calt`, each keeping one cell per character.
- 17 combining marks.
- A 600-unit cell on a 1000-unit em.
- No italic.

Project, source code and documentation: https://github.com/kitasael-burakku/Sumi-eMono. The source code of this release is the repository at tag `v0.009`. To reproduce it, run `git clone https://github.com/kitasael-burakku/Sumi-eMono.git`, `cd Sumi-eMono` and `git checkout v0.009`, then follow the build section of the repository README with Python 3.14 (`python3.14 -m venv .venv`).

## This package

This package holds one of the two forms of the family:

- `Sumi-eMono-0.009-static.zip` has the five static faces.
- `Sumi-eMono-0.009-variable.zip` has the variable font.

Install one form only, not both. Every package contains:

| File | Contents |
|---|---|
| `fonts/` | The TTF files |
| `SHA256SUMS` | SHA-256 of the TTF files |
| `install.sh` | Per-user installer for Linux |
| `examples/` | Configuration examples for Kitty, Fontconfig and QML |
| `OFL.txt`, `OFL-FAQ.txt` | Licence of the fonts and its official FAQ |
| `LICENSE-MIT.txt` | Licence of the installer and the examples |
| `LICENSING.md` | Which licence covers each file |
| `FONTLOG.txt` | Font information and version history |
| `README.md`, `LEEME.md` | This document, in English and Spanish |

## Installing on Linux, for one user, without root

```sh
cd Sumi-eMono-0.009-static        # or Sumi-eMono-0.009-variable
sha256sum -c SHA256SUMS
sh install.sh install --dry-run   # shows what it would do, changes nothing
sh install.sh install             # copies to ~/.local/share/fonts/sumi-emono-static/ and runs fc-cache
sh install.sh status
fc-list 'Sumi\-eMono' family style
```

The variable font installs into `~/.local/share/fonts/sumi-emono-variable/`. The installer:

- checks `SHA256SUMS`;
- keeps a manifest with the hash of each file;
- never overwrites files it did not install;
- refuses to install the static and the variable fonts together.

Uninstall:

```sh
sh install.sh uninstall sumi-emono-static   # or: sumi-emono-variable
```

It removes only the files in its manifest whose hash has not changed.

**Historical versions.** Do not keep the historical "Sumi eMono" 0.007 (with a space) installed together with Sumi-eMono 0.009, because they share their PostScript names. If the installer finds a historical copy installed by hand, it warns you and leaves it alone. Remove it yourself after checking `sh install.sh status`, which lists it as `ajena` (foreign).

**Arch Linux.** The repository has PKGBUILDs for `ttf-sumi-emono` and `ttf-sumi-emono-variable` in `packaging/arch/`. Build them yourself, preferably in a clean chroot. No binary package is distributed, and they are not on the AUR.

**Other systems.** Only Linux has been tested. Windows and macOS have **not** been tested.

## Configuration

Kitty:

```conf
font_family      family="Sumi-eMono" style="Regular"
bold_font        family="Sumi-eMono" style="Bold"
italic_font      family="Sumi-eMono" style="Regular"
bold_italic_font family="Sumi-eMono" style="Bold"
```

With the variable font, use `family="Sumi-eMono" wght=400`, or any weight from 300 to 700. In Qt/QML, use `font.family: "Sumi-eMono"`. To turn the ligatures off, disable `calt`. In Kitty, use `disable_ligatures always`.

**Fontconfig patterns.** In Fontconfig's pattern syntax (`fc-match`, `fc-list` and programs that read a pattern as text), a hyphen starts a size list, so `Sumi-eMono` is read as the family "Sumi". Write `Sumi\-eMono` or `:family=Sumi-eMono` instead. In Fontconfig XML, Kitty, Qt, Pango and CSS, the name is written as is.

## Known limitations

- **No italic.** Applications that ask for italic slant the upright synthetically (observed in Qt, Chromium and Pango) or show an upright face (Kitty with `italic_font auto` shows Medium).
- **No CJK characters.** Chinese, Japanese and Korean text is drawn by a fallback font that your system chooses. In a test with Fontconfig and Pango, that was Noto Sans Mono CJK. How those characters line up with the 600-unit cell depends on the application and the fallback font, and has not been tested in terminals.
- **Tested platforms.** Only Linux has been validated: Fontconfig, FreeType, HarfBuzz, Pango, Kitty 0.51, Qt 6.12 and headless Chromium 159. Windows, macOS, GTK in a real session, other terminals and editors, and browsers outside headless mode are untested.
- **Accents above the ascender.** A few accented capitals (Â, Ĉ, Ĝ, Ĥ) and ĥ rise up to 13 units above the ascender. The tested engines do not clip them.
- **Name records.** The static Regular and the variable font share their family and style names. Install only one form.

## Licence

The fonts, FONTLOG and this documentation are licensed under the **SIL Open Font License 1.1** (`OFL.txt`), with the Reserved Font Name **"Sumi-eMono"**. The Reserved Font Name is a condition of the OFL, **not a registered trademark**: under OFL 1.1, a modified version may use it only with the explicit written permission of the corresponding Copyright Holder. The installer and the configuration examples are licensed under the **MIT License** (`LICENSE-MIT.txt`). `LICENSING.md` lists the files each licence covers.
