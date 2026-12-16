"""9K: OFL.txt, OFL-FAQ.txt and LICENSE-MIT.txt at the root, from the official texts.

The official texts are pinned in packaging/licenses/upstream (SHA256SUMS).
OFL.txt is the official OFL.txt with only its placeholder header replaced by
the approved copyright line; LICENSE-MIT.txt is the SPDX MIT text with only
its placeholder copyright line replaced. OFL-FAQ.txt is copied unchanged.
FONTLOG.txt is hand-written and only checked for presence here.

    PYTHONPATH=scripts python -m phase9k.licenses [--check]
"""
import argparse
from hashlib import sha256

from build_font import ROOT
from phase9k.common import COPYRIGHT, MIT_COPYRIGHT, UPSTREAM

OFL_PLACEHOLDER = """\
Copyright (c) <dates>, <Copyright Holder> (<URL|email>),
with Reserved Font Name <Reserved Font Name>.
Copyright (c) <dates>, <additional Copyright Holder> (<URL|email>),
with Reserved Font Name <additional Reserved Font Name>.
Copyright (c) <dates>, <additional Copyright Holder> (<URL|email>).
"""
MIT_PLACEHOLDER = "Copyright (c) <year> <copyright holders>\n"


def upstream(name):
    pinned = dict(reversed(line.split("  ", 1)) for line in (UPSTREAM / "SHA256SUMS").read_text().splitlines())
    data = (UPSTREAM / name).read_bytes()
    if sha256(data).hexdigest() != pinned[name]:
        raise ValueError(f"{name}: no coincide con la copia oficial fijada")
    return data


def ofl_body():
    """The official OFL text after the placeholder header (unchanged bytes)."""
    text = upstream("OFL-template.txt").decode("ascii")
    if not text.startswith(OFL_PLACEHOLDER):
        raise ValueError("La cabecera de la OFL oficial no es la esperada")
    return text[len(OFL_PLACEHOLDER):]


def texts():
    mit = upstream("MIT-template.txt").decode("ascii")
    if mit.count(MIT_PLACEHOLDER) != 1:
        raise ValueError("La línea de copyright de la MIT oficial no es la esperada")
    return {
        "OFL.txt": (COPYRIGHT + "\n" + ofl_body()).encode("ascii"),
        "OFL-FAQ.txt": upstream("OFL-FAQ.txt"),
        "LICENSE-MIT.txt": mit.replace(MIT_PLACEHOLDER, MIT_COPYRIGHT + "\n").encode("ascii"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not (ROOT / "FONTLOG.txt").exists():
        raise SystemExit("Falta FONTLOG.txt")
    for name, data in texts().items():
        path = ROOT / name
        if args.check:
            if not path.exists() or path.read_bytes() != data:
                raise SystemExit(f"{name} no coincide con su texto oficial: ejecuta phase9k.licenses")
        else:
            path.write_bytes(data)
        print(f"{name}: OK")


if __name__ == "__main__":
    main()
