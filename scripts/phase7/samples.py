"""Phase 7 sample texts, shared by tests, specimens and app benches.

Every character of these samples must be in the cmap of the compiled fonts
(tests/phase7 checks it), so a specimen never depends on a fallback font.
"""

LATIN1 = (
    "¡¿«Qué?»  Ñandú · Pingüino · Façade · Æsir · Œuvre · Øresund · Þing · Straße",
    "© ® ¶ § ° ± × ÷ ¬ ¦ ¤ ¢ £ ¥ µ ª º ¹ ² ³ ¼ ½ ¾",
    "ÀÁÂÃÄÅ ÈÉÊË ÌÍÎÏ ÒÓÔÕÖ ÙÚÛÜ Ý àáâãäå èéêë ìíîï òóôõö ùúûü ýÿ",
)
LATIN_EXT_A = (
    "Łódź · Žluťoučký kůň · Ďábel · Ľubica · Göteborg · İstanbul · ışık",
    "Đorđe · Ħamrun · Ŋoŋ · Ŀlull · ĳsland · Œil · ſ · Ŧ · ĸ",
    "Ąžuolas · Ėglė · Īva · Ųla · Ūdra · Ģirts · Ķegums · Ļaudona · Ņina · Ŗīga",
    "Őrség · Űrhajó · Ĉiuĵaŭde · Ĝis · Ĥoro · Ŝipo · Ŭ · ŉ",
)
GREEK = (
    "Ξεσκεπάζω την ψυχοφθόρα βδελυγμία.",
    "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ αβγδεζηθικλμνξοπρσςτυφχψω",
    "Άά Έέ Ήή Ίί Όό Ύύ Ώώ ΐ ΰ Ϊϊ Ϋϋ · ϑ ϕ ϖ ϵ · ΄ ΅ ·",
)
# Latin letter next to its Greek look-alike: they must stay apart.
CONFUSABLE = (("a", "α"), ("B", "β"), ("v", "ν"), ("p", "ρ"), ("x", "χ"), ("u", "μ"), ("O", "Ω"),
              ("o", "σ"), ("n", "η"), ("i", "ι"), ("k", "κ"), ("y", "γ"), ("t", "τ"), ("w", "ω"))
MATH = (
    "∀ε>0 ∃δ>0: |x−a|<δ ⇒ |f(x)−L|<ε",
    "∑ᵢ₌₁ⁿ xᵢ² ≤ (∑ᵢ xᵢ)²   ∏ₖ (1+aₖ) ≥ 1",
    "∫₀^∞ e^(−x) dx = 1   ∬ f dA   ∮ F·dr   ∂f/∂x   ∇·E = ρ/ε₀",
    "√2 ≈ 1.414   ∛8 = 2   ∜16 = 2   x ∝ y   n → ∞",
    "A ⊆ B ⇔ ∀x (x ∈ A → x ∈ B)   A ∩ ∅ = ∅   A ∪ B ⊇ A",
    "¬(p ∧ q) ≡ ¬p ∨ ¬q   ∴ x ≠ y   ∵ x ∉ A",
    "∠ABC = 90°   AB ⊥ CD   AB ∥ EF   ⌀ 12 mm   R = 4.7 kΩ   µF   2 ℓ",
    "x² + y² = r²   H₂O   CO₂   10⁻³   aₙ₊₁ = aₙ + d",
    "€ 12,50   £ 9   ¥ 300   ₩ 5000   ₹ 80   ₺ 30   ₽ 90   ₿ 0.01   ¢ 5   ƒ(x)",
)
ARROWS = (
    "← ↑ → ↓ ↔ ↕ ↖ ↗ ↘ ↙ ↜ ↝ ↤ ↦ ↩ ↪ ↵ ↺ ↻",
    "⇄ ⇆ ⇐ ⇑ ⇒ ⇓ ⇔ ⇕ ⇤ ⇥",
)
UI = (
    "✓ pass   ✗ fail   ✔ ok   ✘ error   • item   ◦ sub",
    "◉ on  ○ off  ● full  □ box  ■ fill  ◇ ◆ △ ▲ ▽ ▼ ▶ ▸ ◀ ◂ ▪ ▫ ❮ ❯",
    "— en – dash „quote“ ‚q‘ † ‡ ‰ ′ ″ ‹ › ⁄ … �",
)
BOX = (
    "┌─────┬─────┐  ┏━━━━━┳━━━━━┓  ╔═════╦═════╗",
    "│ a   │ b   │  ┃ a   ┃ b   ┃  ║ a   ║ b   ║",
    "├─────┼─────┤  ┣━━━━━╋━━━━━┫  ╠═════╬═════╣",
    "│ c   │ d   │  ┃ c   ┃ d   ┃  ║ c   ║ d   ║",
    "└─────┴─────┘  ┗━━━━━┻━━━━━┛  ╚═════╩═════╝",
    "╭──╮ ╒══╕ ╓──╖ ┍━━┑ ┎──┒  ╌╌ ┄┄ ┈┈ ╍╍ ┅┅ ┉┉  ╱╲╳",
    "╰──╯ ╘══╛ ╙──╜ ┕━━┙ ┖──┚  ╎ ┆ ┊ ╏ ┇ ┋  ╴╵╶╷ ╸╹╺╻ ╼╽╾╿",
)
BLOCKS = (
    "▁▂▃▄▅▆▇█  ▏▎▍▌▋▊▉█  ░▒▓█",
    "▀▄█▌▐ ▖▗▘▙▚▛▜▝▞▟ ▔▕",
    "cpu  ████████▋░░░░  62%",
    "mem  ██████░░░░░░░  43%",
    "▁▂▄▆█▆▄▂▁▂▃▅▇█▇▅▃▂",
)
BRAILLE = (
    "⠠⠎⠥⠍⠊ ⠑⠍⠕⠝⠕  ⠁⠃⠉⠙⠑⠋⠛⠓⠊⠚",
    "⣿⣷⣯⣟⡿⢿⣻⣽⣾  ⡀⡄⡆⡇⣇⣧⣷⣿  ⠁⠂⠄⡀⠈⠐⠠⢀",
    "⢀⣀⣠⣤⣴⣶⣾⣿⣷⣶⣦⣤⣄⣀⡀",
)
TERMINAL = (
    "╭─ Sumi eMono 0.007 ────────────────╮",
    "│ ✓ 1009 caracteres  ⇒  1056 glifos │",
    "╰───────────────────────────────────╯",
    "❯ git status  ↑2 ↓1  ●3 ✗1",
)
ALL = (*LATIN1, *LATIN_EXT_A, *GREEK, *MATH, *ARROWS, *UI, *BOX, *BLOCKS, *BRAILLE, *TERMINAL,
       *(a + b for a, b in CONFUSABLE))
