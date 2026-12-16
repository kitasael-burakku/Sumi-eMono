"""Registrations for Box Drawing, Block Elements and Braille (7D, 7E, 7F)."""
import unicodedata

from phase7 import geometric
from phase7.context import Result, register


def _register_block(start, end, builder, group, strategy):
    for cp in range(start, end + 1):
        name = f"uni{cp:04X}"
        empty = cp == 0x2800

        def build(m, cp=cp):
            return Result(contours=builder(cp))

        register(name, (cp,), strategy="vacío" if empty else strategy,
                 wght="sin tinta" if empty else "invariante", group=group,
                 note=unicodedata.name(chr(cp)))(build)


_register_block(0x2500, 0x257F, geometric.box_drawing, "7D", "geométrico: líneas de caja")
_register_block(0x2580, 0x259F, geometric.block_element, "7E", "geométrico: bloques")
_register_block(0x2800, 0x28FF, geometric.braille, "7F", "geométrico: matriz Braille 2×4")
