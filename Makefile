# Copyright (c) 2026 kitasa-elburakku
# SPDX-License-Identifier: MIT
#
# Sumi-eMono 0.009 from the UFO masters. Writes only to build/; installs nothing.
#
#   make fonts         the six official TTFs in build/0.009 (default)
#   make experimental  only the compiled masters in build/phase7 (for modified versions)
#   make reference     the 0.006 faces the phase 7 suite compares against (build/0.006)
#   make test          the release checks and the phase 7 suite on build/0.009
#   make shape-check   hb-shape --verify on the variable font (needs HarfBuzz utilities)
#   make dist          the release ZIPs and their SHA256SUMS in dist/v0.009 (not versioned)
#   make clean         remove everything in build/ except the pinned manifests
#
# Chain: 0.005 Regular (cubic master) -> 0.006 masters -> 0.007 experimental
# (sources/phase7) -> 0.007 (name table only) -> 0.009 (name table and
# head.fontRevision only). Every step is checked against a pinned SHA-256
# manifest, so any change to the sources stops `make fonts`: see README.md,
# "Modifying the typeface".
PYTHON ?= python3
PY := PYTHONPATH=scripts PYTHONDONTWRITEBYTECODE=1 $(PYTHON)

.DEFAULT_GOAL := fonts
.PHONY: fonts experimental reference test shape-check dist clean

experimental:
	$(PY) scripts/build_font.py
	$(PY) -m phase6.build
	$(PY) -m phase7.build
	$(PY) -m phase7.manifest

fonts: experimental
	cd build/phase7 && sha256sum -c --quiet SHA256SUMS
	$(PY) -m phase7.release
	sha256sum -c --quiet build/0.007/SHA256SUMS
	$(PY) -m phase9k.licenses --check
	$(PY) -m phase9k.release
	$(PY) -m phase9k.consolidate
	sha256sum -c build/0.009/SHA256SUMS

reference: experimental
	$(PY) -m phase6.release
	sha256sum -c --quiet build/0.006/SHA256SUMS

test: fonts reference
	PYTHONPATH=scripts:tests/phase7 PYTHONDONTWRITEBYTECODE=1 $(PYTHON) tests/public/check_release_009.py

shape-check: fonts
	hb-shape --verify --variations=wght=537 build/0.009/variable/Sumi-eMono-Variable.ttf 'x<~~>y Á ü ĵ ď ∉ ≠ ≠ Ά Ά 0 O o'

dist: fonts
	$(PY) -m package_release
	$(PY) -m package_release --check
	cd dist/v0.009 && sha256sum -c SHA256SUMS

clean:
	find build -type f ! -name SHA256SUMS -delete
	find build -mindepth 1 -type d -empty -delete
