"""Modern Greek alphabet and mathematical variants (7G).

Capitals shared with Latin reuse the approved Latin outlines as components.
The other capitals and every small letter except omicron are drawn with the
calibrated nib. The small letters keep the Greek conventions that separate
them from Latin look-alikes: α has no straight stem and crosses into a tail,
ν has a curved right arm, ρ hangs from the bowl, χ descends, μ descends at the
left, η descends at the right and υ has no stem.
"""
from phase7.context import Result, register
from phase7.glyphs_latin import letter, register_composites

SHARED = {
    "Alpha": "A", "Beta": "B", "Epsilon": "E", "Zeta": "Z", "Eta": "H", "Iota": "I", "Kappa": "K",
    "Mu": "M", "Nu": "N", "Omicron": "O", "Rho": "P", "Tau": "T", "Upsilon": "Y", "Chi": "X",
    "omicron": "o",
}
CODES = {
    "Alpha": 0x0391, "Beta": 0x0392, "Gamma": 0x0393, "Delta": 0x0394, "Epsilon": 0x0395, "Zeta": 0x0396,
    "Eta": 0x0397, "Theta": 0x0398, "Iota": 0x0399, "Kappa": 0x039A, "Lambda": 0x039B, "Mu": 0x039C,
    "Nu": 0x039D, "Xi": 0x039E, "Omicron": 0x039F, "Pi": 0x03A0, "Rho": 0x03A1, "Sigma": 0x03A3,
    "Tau": 0x03A4, "Upsilon": 0x03A5, "Phi": 0x03A6, "Chi": 0x03A7, "Psi": 0x03A8, "Omega": 0x03A9,
    "alpha": 0x03B1, "beta": 0x03B2, "gamma": 0x03B3, "delta": 0x03B4, "epsilon": 0x03B5, "zeta": 0x03B6,
    "eta": 0x03B7, "theta": 0x03B8, "iota": 0x03B9, "kappa": 0x03BA, "lambda": 0x03BB, "mu": 0x03BC,
    "nu": 0x03BD, "xi": 0x03BE, "omicron": 0x03BF, "pi": 0x03C0, "rho": 0x03C1, "sigmafinal": 0x03C2,
    "sigma": 0x03C3, "tau": 0x03C4, "upsilon": 0x03C5, "phi": 0x03C6, "chi": 0x03C7, "psi": 0x03C8,
    "omega": 0x03C9,
}
GREEK_BASES = tuple(CODES)
# Upper-left anchor for the tonos of capitals (forced NFD path) and the shift
# of the precomposed capital that makes room for it in the cell.
# Capital + tonos: (tonos anchor x, base shift[, horizontal scale of the base]).
# The tonos extends ~37 units left of its anchor in Bold, so the anchor stays
# at x ≥ 38; Ω is scaled to 94 % because shifting alone would leave the cell.
TONOS = {"Alpha": (150, 0), "Epsilon": (38, 54), "Eta": (38, 54), "Iota": (38, 54), "Omicron": (40, 40),
         "Upsilon": (40, 45), "Omega": (38, 42, .94)}

# Skeletons (Regular). Capitals: 0..630, small letters: 0..470, ascender 651,
# descender -199. Centrelines sit one nib half-width inside those lines.
DRAWN = {
    "Gamma": ("M 124 37 L 124 593 L 500 593",),
    "Delta": ("M 300 593 L 66 37 L 534 37 Z",),
    "Lambda": ("M 62 37 L 300 593 L 538 37",),
    "Xi": ("M 96 593 L 504 593", "M 156 318 L 444 318", "M 88 37 L 512 37"),
    "Pi": ("M 118 37 L 118 593 L 482 593 L 482 37",),
    "Sigma": ("M 512 593 L 98 593 L 330 318 L 98 37 L 516 37",),
    "Phi": ("M 300 484 C 422 484 518 416 518 316 C 518 216 422 148 300 148 C 178 148 82 216 82 316 "
            "C 82 416 178 484 300 484 Z", "M 300 593 L 300 37"),
    "Psi": ("M 300 593 L 300 37", "M 86 593 L 86 440 C 86 300 178 224 300 224 C 422 224 514 300 514 440 L 514 593"),
    "Omega": ("M 82 37 L 218 37 C 128 112 80 214 80 332 C 80 492 176 593 300 593 C 424 593 520 492 520 332 "
              "C 520 214 472 112 382 37 L 518 37",),
    "alpha": ("M 300 433 C 180 433 86 350 86 232 C 86 116 172 37 262 37 C 352 37 412 120 448 230 "
              "C 470 300 484 380 490 433",
              "M 398 160 C 420 90 450 37 512 37 C 524 37 536 40 546 46"),
    "beta": ("M 118 -162 L 118 470 C 118 576 188 614 282 614 C 384 614 442 566 442 492 "
             "C 442 420 386 380 300 376 C 426 370 494 306 494 210 C 494 98 414 37 306 37 "
             "C 226 37 162 64 118 116",),
    # Open form: a loop at the junction would close in Regular and Bold.
    "gamma": ("M 66 433 C 138 433 214 330 300 50", "M 524 433 C 452 300 360 150 300 50",
              "M 300 50 C 296 -40 292 -110 300 -170"),
    "delta": ("M 300 384 C 412 384 486 312 486 210 C 486 104 412 37 300 37 C 188 37 114 104 114 210 "
              "C 114 312 188 384 300 384 Z",
              "M 300 384 C 210 420 172 470 172 526 C 172 590 238 614 322 614 C 384 614 430 602 462 584"),
    "epsilon": ("M 474 398 C 436 424 386 433 326 433 C 214 433 152 398 152 340 C 152 282 206 252 292 252 "
                "L 352 252",
                "M 292 252 C 184 252 120 212 120 142 C 120 72 192 37 314 37 C 386 37 444 54 482 88"),
    "zeta": ("M 156 614 L 456 614 C 290 530 128 390 128 222 C 128 110 202 56 324 46 "
             "C 420 38 456 8 456 -56 C 456 -110 420 -146 360 -162",),
    "eta": ("M 122 433 L 122 37", "M 122 318 C 164 400 222 433 302 433 C 412 433 472 378 472 278 L 472 -162"),
    "theta": ("M 300 614 C 420 614 490 500 490 326 C 490 152 420 37 300 37 C 180 37 110 152 110 326 "
              "C 110 500 180 614 300 614 Z", "M 116 330 L 484 330"),
    "iota": ("M 252 433 L 252 146 C 252 74 292 37 352 37 C 384 37 412 44 434 58",),
    "kappa": ("M 138 433 L 138 37", "M 462 433 L 146 196", "M 254 278 L 480 37"),
    "lambda": ("M 112 614 L 150 614 C 214 614 248 584 290 474 L 482 37", "M 298 420 L 110 37"),
    "mu": ("M 130 433 L 130 -162", "M 130 160 C 158 76 218 37 292 37 C 394 37 456 100 462 200",
           "M 462 433 L 462 112 C 462 64 482 37 522 37"),
    "nu": ("M 86 433 L 268 37 C 386 122 476 262 482 433",),
    "xi": ("M 162 614 L 440 614", "M 424 614 C 252 610 172 560 172 490 C 172 420 242 390 362 390",
           "M 362 390 C 200 390 122 320 122 222 C 122 112 202 52 330 42 C 420 34 452 4 452 -56 "
           "C 452 -110 414 -148 354 -162"),
    "pi": ("M 66 433 L 534 433", "M 184 433 L 184 37", "M 418 433 L 418 112 C 418 62 444 37 494 37"),
    "rho": ("M 120 -162 L 120 240 C 120 362 198 433 302 433 C 412 433 486 350 486 235 C 486 120 412 37 302 37 "
            "C 224 37 162 72 126 132",),
    "sigma": ("M 546 433 L 300 433 C 182 433 110 350 110 235 C 110 120 190 37 300 37 C 410 37 486 120 486 235 "
              "C 486 352 420 433 300 433",),
    "sigmafinal": ("M 486 402 C 446 426 396 433 346 433 C 204 433 120 350 120 236 C 120 130 192 62 300 56 "
                   "C 402 50 444 20 444 -50 C 444 -110 404 -150 344 -162",),
    "tau": ("M 78 433 L 522 433", "M 300 433 L 300 136 C 300 72 332 37 392 37 C 422 37 444 44 464 58"),
    "upsilon": ("M 112 433 L 112 212 C 112 102 190 37 300 37 C 412 37 490 102 490 214 C 490 330 460 402 420 433",),
    "phi": ("M 300 -162 L 300 330 C 300 398 330 433 372 433 C 452 433 512 350 512 238 C 512 126 420 50 300 50 "
            "C 180 50 88 126 88 238 C 88 320 120 384 168 414",),
    "chi": ("M 78 433 C 152 433 204 352 300 128 C 360 -12 406 -162 504 -162", "M 504 433 L 98 -162"),
    "psi": ("M 300 614 L 300 -162", "M 98 433 L 98 262 C 98 130 180 60 300 60 C 420 60 502 130 502 262 L 502 433"),
    "omega": ("M 162 433 C 102 380 82 302 82 222 C 82 102 142 37 212 37 C 272 37 300 92 300 182 L 300 262",
              "M 300 182 C 300 92 328 37 388 37 C 458 37 518 102 518 222 C 518 302 498 380 438 433"),
    "theta.math": ("M 116 214 L 116 128 C 116 66 160 37 222 37 C 334 37 412 162 412 360 C 412 522 360 614 282 614 "
                   "C 212 614 182 562 182 502 C 182 404 300 332 524 332",),
    "phi.math": ("M 300 433 C 410 433 486 350 486 235 C 486 120 410 37 300 37 C 190 37 114 120 114 235 "
                 "C 114 350 190 433 300 433 Z", "M 300 614 L 300 -162"),
    "pi.math": ("M 62 433 L 538 433", "M 152 433 C 102 380 90 302 90 222 C 90 102 142 37 212 37 "
                "C 272 37 300 92 300 182 L 300 262", "M 300 182 C 300 92 328 37 388 37 C 458 37 510 102 510 222 "
                "C 510 302 498 380 448 433"),
    "epsilon.lunate": ("M 476 412 C 434 427 382 433 322 433 C 202 433 122 350 122 235 C 122 120 202 37 322 37 "
                       "C 382 37 434 43 476 58", "M 124 240 L 400 240"),
}
EXTRA = {"Theta": ("O", "M 136 316 L 464 316")}  # bar joined to the ring in every master
CODE_EXTRA = {"theta.math": 0x03D1, "phi.math": 0x03D5, "pi.math": 0x03D6, "epsilon.lunate": 0x03F5}

TOP_X = {"iota": 252, "upsilon": 300, "alpha": 290, "eta": 296, "omega": 300, "epsilon": 300}


def anchors_for(m, name, shared=None):
    if shared:
        anchors = {k: v for k, v in m.anchors(shared).items() if not k.startswith("_")}
    else:
        x = TOP_X.get(name, 300)
        anchors = {"top": (x, 664 if name[0].isupper() else 531)}
    if name in TONOS:
        x, *_ = TONOS[name]
        anchors["tonos"] = (x, 604)
    return anchors


def _register(name):
    code = CODES.get(name) or CODE_EXTRA.get(name)
    if name in SHARED:
        base = SHARED[name]

        @register(name, (code,), strategy="compuesto (forma compartida con el latín)", deps=(base,), group="7G")
        def _(m, base=base, name=name):
            return Result(components=[(base, 0, 0)], anchors=anchors_for(m, name, base), width=600)
    elif name in EXTRA:
        base, bar = EXTRA[name]

        @register(name, (code,), strategy=f"{base} aprobada y trazo", deps=(base,), group="7G")
        def _(m, base=base, bar=bar, name=name):
            result = letter(m, m.outline(base), bar, keep_y=False)
            result.anchors = anchors_for(m, name, base)
            return result
    else:
        @register(name, (code,), strategy="trazo", group="7G")
        def _(m, name=name):
            result = letter(m, *DRAWN[name])
            result.anchors = anchors_for(m, name)
            return result


for _name in (*CODES, *CODE_EXTRA):
    _register(_name)


def _register_tonos_capital(name, base):
    from phase7.repertoire import glyph_name
    from phase7.context import existing

    @register(name, (CAPITAL_TONOS[name],), strategy="compuesto (base desplazada)", deps=(base, "tonos.case"),
              group="7G", note="tonos a la izquierda; la mayúscula se desplaza para dejarle sitio")
    def _(m):
        x, shift, *scale = TONOS[base]
        scale = scale[0] if scale else 1
        tx, ty = x, 604
        mx, my = m.anchors("tonos.case")["_tonos"]
        anchors = {k: (round(ax * scale + shift), ay) for k, (ax, ay) in m.anchors(base).items()
                   if not k.startswith("_")}
        placed = (base, shift, 0, (scale, 0, 0, 1)) if scale != 1 else (base, shift, 0)
        return Result(components=[placed, ("tonos.case", tx - mx, ty - my)], anchors=anchors)


CAPITAL_TONOS = {"Alphatonos": 0x0386, "Epsilontonos": 0x0388, "Etatonos": 0x0389, "Iotatonos": 0x038A,
                 "Omicrontonos": 0x038C, "Upsilontonos": 0x038E, "Omegatonos": 0x038F}
TONOS_PAIRS = (("Alphatonos", "Alpha"), ("Epsilontonos", "Epsilon"), ("Etatonos", "Eta"),
               ("Iotatonos", "Iota"), ("Omicrontonos", "Omicron"), ("Upsilontonos", "Upsilon"),
               ("Omegatonos", "Omega"))
for _name, _base in TONOS_PAIRS:
    _register_tonos_capital(_name, _base)


def shifted_tonos_capitals():
    """(precomposed, base) pairs whose base the precomposed glyph moves or scales.

    GPOS can move only the mark, so for these the decomposed sequence is
    composed into the precomposed glyph by a ccmp ligature (7K).
    """
    return tuple((name, base) for name, base in TONOS_PAIRS
                 if TONOS[base][1] != 0 or len(TONOS[base]) > 2)

register_composites(greek=True)
