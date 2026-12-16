# Sumi eMono · fase 7 · cobertura por bloque

Documento generado por `scripts/phase7/manifest.py` a partir de las fuentes compiladas en `build/phase7/` y de los datos Unicode fijados (16.0.0). No se edita a mano. El manifiesto completo, con un registro por punto de código, está en `build/phase7/manifest.csv`.

## Recuento

| Concepto | Cantidad |
| --- | ---: |
| Caracteres codificados | 1009 |
| Aprobados en 0.006 | 135 |
| Nuevos en 0.007 | 874 |
| Glifos | 1056 |
| Marcas combinantes codificadas | 17 |
| Glifos auxiliares sin código nuevos | 4 |
| Bloques completos | 6 |
| Bloques parciales | 15 |
| Exclusiones con motivo | 1572 |
| Sin glifo por semántica (controles, reservados) | 107 |

Un bloque es **completo** cuando todo punto de código asignado que admite representación tiene glifo: los caracteres gráficos (letras, marcas, cifras, puntuación y símbolos), los espacios (Zs) y los caracteres de formato (Cf). Los controles (Cc) y los reservados (Cn) no admiten representación, no reciben glifo y no cuentan como falta; en el manifiesto su estado es «sin glifo: control» o «sin glifo: reservado», no «excluido». Un bloque **parcial** no se declara completo: sus exclusiones aparecen abajo con su motivo.

## Clases en los bloques completos

Puntos de código con glifo / puntos de código de cada clase.

| Bloque | Gráficos | Espacios (Zs) | Formato (Cf) | Controles (Cc) | Reservados (Cn) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Basic Latin | 94 / 94 | 1 / 1 | — | 0 / 33 | — |
| Latin-1 Supplement | 94 / 94 | 1 / 1 | 1 / 1 | 0 / 32 | — |
| Latin Extended-A | 128 / 128 | — | — | — | — |
| Box Drawing | 128 / 128 | — | — | — | — |
| Block Elements | 32 / 32 | — | — | — | — |
| Braille Patterns | 256 / 256 | — | — | — | — |

Espacios y formato con glifo: U+0020 y U+00A0 son celdas de 600 sin tinta; U+00AD (guion condicional) es invisible y sin avance dentro de la línea y su glifo (el guion) solo aparece en un corte de línea. U+2800 (patrón Braille vacío) es un carácter gráfico (So) sin tinta.

## Bloques

| Bloque | Puntos | Asignados | Con glifo | Sin glifo por semántica | Excluidos | Estado |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Basic Latin | 128 | 128 | 95 | 33 | 0 | completo |
| Latin-1 Supplement | 128 | 128 | 96 | 32 | 0 | completo |
| Latin Extended-A | 128 | 128 | 128 | 0 | 0 | completo |
| Latin Extended-B | 208 | 208 | 1 | 0 | 207 | parcial |
| Spacing Modifier Letters | 80 | 80 | 8 | 0 | 72 | parcial |
| Combining Diacritical Marks | 112 | 112 | 17 | 0 | 95 | parcial |
| Greek and Coptic | 144 | 135 | 77 | 9 | 58 | parcial |
| Phonetic Extensions | 128 | 128 | 4 | 0 | 124 | parcial |
| General Punctuation | 112 | 111 | 18 | 1 | 93 | parcial |
| Superscripts and Subscripts | 48 | 42 | 41 | 6 | 1 | parcial |
| Currency Symbols | 48 | 33 | 6 | 15 | 27 | parcial |
| Letterlike Symbols | 80 | 80 | 4 | 0 | 76 | parcial |
| Arrows | 112 | 112 | 29 | 0 | 83 | parcial |
| Mathematical Operators | 256 | 256 | 42 | 0 | 214 | parcial |
| Miscellaneous Technical | 256 | 256 | 1 | 0 | 255 | parcial |
| Box Drawing | 128 | 128 | 128 | 0 | 0 | completo |
| Block Elements | 32 | 32 | 32 | 0 | 0 | completo |
| Geometric Shapes | 96 | 96 | 19 | 0 | 77 | parcial |
| Dingbats | 192 | 192 | 6 | 0 | 186 | parcial |
| Braille Patterns | 256 | 256 | 256 | 0 | 0 | completo |
| Specials | 16 | 5 | 1 | 11 | 4 | parcial |

## Exclusiones por bloque

### Latin Extended-B

- fuera de la selección de la fase 7 para Latin Extended-B (207): U+0180–U+0191, U+0193–U+024F

### Spacing Modifier Letters

- fuera de la selección de la fase 7 para Spacing Modifier Letters (72): U+02B0–U+02C5, U+02C8–U+02D7, U+02DE–U+02FF

### Combining Diacritical Marks

- fuera de la selección de la fase 7 para Combining Diacritical Marks (95): U+0305, U+0309, U+030D–U+0311, U+0313–U+0325, U+0329–U+0337, U+0339–U+0343, U+0345–U+036F

### Greek and Coptic

- letra arcaica (heta, sampi arcaica); fuera de la selección del griego moderno (4): U+0370–U+0373
- signo numérico griego; fuera de la selección (2): U+0374–U+0375
- digamma panfilia; letra arcaica (2): U+0376–U+0377
- ypogegrammeni (iota suscrita): ortografía politónica fuera de alcance (1): U+037A
- sigma lunada invertida o con punto; uso editorial fuera de alcance (3): U+037B–U+037D
- yot; uso lingüístico especializado (1): U+037F
- kai; símbolo especializado (2): U+03CF, U+03D7
- variante beta curva; solo se incluyen ϑ ϕ ϖ ϵ como variantes matemáticas (1): U+03D0
- variantes de upsilon con gancho; fuera de la selección (3): U+03D2–U+03D4
- letras arcaicas y numéricas (qoppa, stigma, digamma, koppa, sampi) (10): U+03D8–U+03E1
- letras coptas del bloque griego; otro sistema de escritura (14): U+03E2–U+03EF
- variantes matemáticas no seleccionadas (ϰ ϱ ϲ ϳ ϴ) (5): U+03F0–U+03F4
- variantes y letras especializadas (épsilon invertida, sho, san, sigmas lunadas) (10): U+03F6–U+03FF

### Phonetic Extensions

- fuera de la selección de la fase 7 para Phonetic Extensions (124): U+1D00–U+1D61, U+1D66–U+1D7F

### General Punctuation

- espacio o separador de anchura especial; incompatible con la celda fija sin tratamiento propio (15): U+2000–U+200A, U+2028–U+2029, U+202F, U+205F
- formato: invisible por semántica; queda fuera de alcance sin un tratamiento específico (25): U+200B–U+200F, U+202A–U+202E, U+2060–U+2064, U+2066–U+206F
- fuera de la selección de la fase 7 para General Punctuation (53): U+2010–U+2012, U+2015–U+2017, U+201B, U+201F, U+2023–U+2025, U+2027, U+2031, U+2034–U+2038, U+203B–U+2043, U+2045–U+205E

### Superscripts and Subscripts

- fuera de la selección de la fase 7 para Superscripts and Subscripts (1): U+2094

### Currency Symbols

- fuera de la selección de la fase 7 para Currency Symbols (27): U+20A0–U+20A8, U+20AA–U+20AB, U+20AD–U+20B8, U+20BB–U+20BC, U+20BE, U+20C0

### Letterlike Symbols

- fuera de la selección de la fase 7 para Letterlike Symbols (76): U+2100–U+2112, U+2114–U+2121, U+2123–U+2125, U+2127–U+212A, U+212C–U+214F

### Arrows

- fuera de la selección de la fase 7 para Arrows (83): U+219A–U+219B, U+219E–U+21A3, U+21A5, U+21A7–U+21A8, U+21AB–U+21B4, U+21B6–U+21B9, U+21BC–U+21C3, U+21C5, U+21C7–U+21CF, U+21D6–U+21E3, U+21E6–U+21FF

### Mathematical Operators

- fuera de la selección de la fase 7 para Mathematical Operators (214): U+2201, U+220A, U+220C–U+220E, U+2210, U+2214–U+2217, U+2219, U+221F, U+2221–U+2224, U+2226, U+222D, U+222F–U+2233, U+2236–U+2247, U+2249–U+225F, U+2262–U+2263, U+2266–U+2281, U+2284–U+2285, U+2288–U+22A4, U+22A6–U+22C4, U+22C6–U+22FF

### Miscellaneous Technical

- fuera de la selección de la fase 7 para Miscellaneous Technical (255): U+2301–U+23FF

### Geometric Shapes

- fuera de la selección de la fase 7 para Geometric Shapes (77): U+25A2–U+25A9, U+25AC–U+25B1, U+25B4–U+25B5, U+25B7, U+25B9–U+25BB, U+25BE–U+25BF, U+25C1, U+25C3–U+25C5, U+25C8, U+25CA, U+25CD–U+25CE, U+25D0–U+25E5, U+25E7–U+25FF

### Dingbats

- fuera de la selección de la fase 7 para Dingbats (186): U+2700–U+2712, U+2715–U+2716, U+2719–U+276D, U+2770–U+27BF

### Specials

- formato: invisible por semántica; queda fuera de alcance sin un tratamiento específico (3): U+FFF9–U+FFFB
- fuera de la selección de la fase 7 para Specials (1): U+FFFC

## Glifos auxiliares sin código

| Glifo | Avance | Estrategia | wght | Compatibilidad | Nota |
| --- | ---: | --- | --- | --- | --- |
| `caroncomb.alt` | 0 | derivado del apóstrofo | variable | alineado | carón vertical de ď ľ ť Ľ (sin código propio) |
| `tonoscomb` | 0 | trazo | variable | armonizado | tonos griego sobre minúscula (sin código propio) |
| `tonos.case` | 0 | trazo | variable | armonizado | tonos a la izquierda de la mayúscula (sin código propio) |
| `iogonek.dotless` | 600 | compuesto | variable | compuesto | į sin punto ante una marca superior (ccmp) |
