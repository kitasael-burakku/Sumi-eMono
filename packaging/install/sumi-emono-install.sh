#!/bin/sh
# Sumi-eMono: per-user install, update and uninstall (Linux, Fontconfig).
# Copyright (c) 2026 kitasa-elburakku. SPDX-License-Identifier: MIT
#
#   sh sumi-emono-install.sh install   [--from DIR] [--dest DIR] [--allow-both] [--no-cache] [--dry-run]
#   sh sumi-emono-install.sh uninstall VARIANT [--dest DIR] [--no-cache] [--dry-run]
#   sh sumi-emono-install.sh status    [--dest DIR]
#
# A package directory (--from, default: the directory of this script) holds
# VARIANT (identifier and version), SHA256SUMS and fonts/*.ttf. The faces go to
# DEST/VARIANT/ (DEST defaults to ${XDG_DATA_HOME:-$HOME/.local/share}/fonts)
# with a manifest that lists every file and its SHA-256. The script:
#   * verifies SHA256SUMS before copying anything;
#   * never overwrites or deletes a file it did not install (manifest + hash);
#   * refuses to install the static and the variable of one family together
#     unless --allow-both (Fontconfig then offers both: see the documentation);
#   * updates in place when the same variant is already installed;
#   * runs fc-cache on DEST only (no system-wide cache, no sudo).
# Nothing outside DEST is touched. Uninstall keeps files whose hash changed.
# Copies of the same files that this script did not install (for instance the
# historical "Sumi eMono" 0.007, which shares the PostScript names) are
# reported with their family and version, never modified.
set -eu

PROG=sumi-emono-install
MANIFEST=.sumi-emono-manifest
KNOWN="sumi-emono-static sumi-emono-variable sumi-emono-nl-static sumi-emono-nl-variable sumi-emono-nerd-static sumi-emono-nerd-variable"

die() { printf '%s: %s\n' "$PROG" "$*" >&2; exit 1; }
say() { printf '%s: %s\n' "$PROG" "$*"; }

sha() {
    if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1
    elif command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | cut -d' ' -f1
    else die "se necesita sha256sum o shasum"; fi
}

sibling() {
    case "$1" in
        sumi-emono-static) echo sumi-emono-variable ;;
        sumi-emono-variable) echo sumi-emono-static ;;
        sumi-emono-nl-static) echo sumi-emono-nl-variable ;;
        sumi-emono-nl-variable) echo sumi-emono-nl-static ;;
        sumi-emono-nerd-static) echo sumi-emono-nerd-variable ;;
        sumi-emono-nerd-variable) echo sumi-emono-nerd-static ;;
        *) die "variante desconocida: $1" ;;
    esac
}

known() { for k in $KNOWN; do [ "$k" = "$1" ] && return 0; done; return 1; }

run() { if [ "$DRY" = 1 ]; then say "(simulación) $*"; else "$@"; fi; }

# "family version" of a font file, when Fontconfig's fc-query is available.
describe() {
    command -v fc-query >/dev/null 2>&1 || return 0
    fc-query -f '%{family[0]}|%{fontversion}\n' "$1" 2>/dev/null | head -n 1 |
        awk -F'|' '$2 != "" { printf "%s %.3f", $1, $2 / 65536 }'
}

# Warn about a foreign copy; explain the historical name when it is one.
foreign() {
    info=$(describe "$1")
    say "aviso: copia ajena en $1${info:+ ($info)}: no se toca; Fontconfig verá las dos"
    case "$info" in
        "Sumi eMono "*) say "aviso: es la denominación histórica «Sumi eMono»; comparte nombres PostScript con Sumi-eMono. Se recomienda no mantener las dos versiones instaladas" ;;
    esac
}

refresh_cache() {
    [ "$CACHE" = 1 ] || return 0
    if command -v fc-cache >/dev/null 2>&1; then run fc-cache -f "$DEST" >/dev/null 2>&1 || say "aviso: fc-cache falló"
    else say "aviso: fc-cache no está disponible; las aplicaciones verán los cambios al reiniciar"; fi
}

# Remove the files listed in a manifest whose hash still matches. Sets KEPT to
# the number of kept (modified) files; never removes anything not listed.
remove_listed() {
    dir=$1; KEPT=0
    while IFS= read -r line; do
        case "$line" in '#'*|'') continue ;; esac
        hash=${line%%  *}; name=${line#*  }
        case "$name" in */*|.*) die "manifiesto con una ruta no válida: $name" ;; esac
        file="$dir/$name"
        [ -e "$file" ] || continue
        if [ "$(sha "$file")" = "$hash" ]; then run rm -f "$file"
        else say "se conserva $file: cambió desde la instalación"; KEPT=$((KEPT + 1)); fi
    done < "$dir/$MANIFEST"
}

ACTION=${1:-}; [ $# -gt 0 ] && shift
FROM=$(cd "$(dirname "$0")" && pwd)
DEST=${XDG_DATA_HOME:-$HOME/.local/share}/fonts
BOTH=0; CACHE=1; DRY=0; TARGET=
while [ $# -gt 0 ]; do
    case "$1" in
        --from) FROM=$2; shift 2 ;;
        --dest) DEST=$2; shift 2 ;;
        --allow-both) BOTH=1; shift ;;
        --no-cache) CACHE=0; shift ;;
        --dry-run) DRY=1; shift ;;
        -h|--help) sed -n '2,8p' "$0"; exit 0 ;;
        -*) die "opción desconocida: $1" ;;
        *) TARGET=$1; shift ;;
    esac
done

case "$ACTION" in
install)
    [ -f "$FROM/VARIANT" ] || die "$FROM no es un paquete de Sumi-eMono (falta VARIANT)"
    read -r VARIANT VERSION < "$FROM/VARIANT"
    known "$VARIANT" || die "VARIANT desconocida: $VARIANT"
    (cd "$FROM" && sha256sum -c --quiet SHA256SUMS) || die "SHA256SUMS no coincide: paquete dañado"
    TARGETDIR="$DEST/$VARIANT"
    OTHER="$DEST/$(sibling "$VARIANT")"
    if [ -f "$OTHER/$MANIFEST" ] && [ "$BOTH" = 0 ]; then
        die "ya está instalada $(sibling "$VARIANT") en $OTHER. Desinstálala o usa --allow-both"
    fi
    if [ -d "$TARGETDIR" ] && [ ! -f "$TARGETDIR/$MANIFEST" ] && [ -n "$(ls -A "$TARGETDIR")" ]; then
        die "$TARGETDIR existe y no lo creó este instalador: no se modifica"
    fi
    # Files with the same name elsewhere in DEST are not ours: warn, never touch.
    for ttf in "$FROM"/fonts/*.ttf; do
        base=$(basename "$ttf")
        find "$DEST" -name "$base" ! -path "$TARGETDIR/*" 2>/dev/null | while IFS= read -r dup; do
            foreign "$dup"
        done
    done
    if [ -f "$TARGETDIR/$MANIFEST" ]; then
        old=$(sed -n 's/^# version //p' "$TARGETDIR/$MANIFEST")
        say "actualizando $VARIANT $old -> $VERSION"
        remove_listed "$TARGETDIR"
        [ "$KEPT" = 0 ] || die "$KEPT archivos modificados a mano en $TARGETDIR: revisa antes de actualizar"
    fi
    run mkdir -p "$TARGETDIR"
    tmp="$TARGETDIR/$MANIFEST.new"
    if [ "$DRY" = 0 ]; then printf '# %s\n# version %s\n' "$VARIANT" "$VERSION" > "$tmp"; fi
    for ttf in "$FROM"/fonts/*.ttf; do
        base=$(basename "$ttf")
        if [ -e "$TARGETDIR/$base" ] && [ "$DRY" = 0 ]; then die "$TARGETDIR/$base existe y no figura en el manifiesto"; fi
        run cp "$ttf" "$TARGETDIR/$base"
        run chmod 0644 "$TARGETDIR/$base"
        if [ "$DRY" = 0 ]; then printf '%s  %s\n' "$(sha "$TARGETDIR/$base")" "$base" >> "$tmp"; fi
    done
    run mv "$tmp" "$TARGETDIR/$MANIFEST"
    refresh_cache
    say "instalada $VARIANT $VERSION en $TARGETDIR"
    ;;
uninstall)
    [ -n "$TARGET" ] || die "indica la variante: $KNOWN"
    known "$TARGET" || die "variante desconocida: $TARGET"
    TARGETDIR="$DEST/$TARGET"
    [ -f "$TARGETDIR/$MANIFEST" ] || die "$TARGET no está instalada en $DEST (sin manifiesto)"
    remove_listed "$TARGETDIR"
    if [ "$KEPT" = 0 ]; then
        run rm -f "$TARGETDIR/$MANIFEST"
        run rmdir "$TARGETDIR" 2>/dev/null || say "se conserva $TARGETDIR: contiene archivos ajenos"
    else
        say "se conserva el manifiesto: $KEPT archivos modificados siguen en $TARGETDIR"
    fi
    refresh_cache
    say "desinstalada $TARGET"
    ;;
status)
    found=0
    for k in $KNOWN; do
        if [ -f "$DEST/$k/$MANIFEST" ]; then
            found=1
            printf '%s %s %s\n' "$k" "$(sed -n 's/^# version //p' "$DEST/$k/$MANIFEST")" "$DEST/$k"
        fi
    done
    [ "$found" = 1 ] || say "ninguna variante instalada en $DEST"
    # Sumi files this script did not install (outside the variant folders).
    find "$DEST" -name 'Sumi-eMono*.ttf' 2>/dev/null | while IFS= read -r file; do
        dir=$(dirname "$file")
        if [ -f "$dir/$MANIFEST" ] && known "$(basename "$dir")"; then continue; fi
        info=$(describe "$file")
        printf 'ajena %s %s\n' "${info:-?}" "$file"
    done
    ;;
*)
    sed -n '2,8p' "$0"; exit 2 ;;
esac
