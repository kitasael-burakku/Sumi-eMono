# Textos oficiales de licencia (copias sin modificar)

Descargados el 15 de diciembre de 2026. `SHA256SUMS` fija los bytes descargados.

| Archivo | Origen | Uso |
|---|---|---|
| `OFL-template.txt` | <https://openfontlicense.org/documents/OFL.txt> (enlazado desde «SIL Open Font License Official Text» y «How to apply the OFL») | Base de `OFL.txt`: solo se sustituye la cabecera de marcadores `<dates>`, `<Copyright Holder>`… por la línea de copyright aprobada |
| `OFL-FAQ.txt` | <https://openfontlicense.org/documents/OFL-FAQ.txt> | Se copia tal cual, como recomienda el punto 4.2.4 de la FAQ |
| `MIT-template.txt` | <https://raw.githubusercontent.com/spdx/license-list-data/main/text/MIT.txt> (lista de licencias SPDX; mismo texto que <https://opensource.org/license/mit>, que usa comillas tipográficas) | Base de `LICENSE-MIT.txt`: solo se sustituye la línea `Copyright (c) <year> <copyright holders>` |

`scripts/phase9k/licenses.py` genera los archivos de la raíz a partir de estas copias y comprueba con `--check` que siguen coincidiendo.
