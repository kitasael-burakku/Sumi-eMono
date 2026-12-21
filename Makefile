# Copyright (c) 2026 kitasa-elburakku
# SPDX-License-Identifier: MIT
#
# Sumi-eMono 0.010 from the UFO masters. Writes only to build/ and dist/;
# installs nothing.
#
#   make fonts         the 24 official files of build/0.010 (default)
#   make experimental  the compiled masters only, in build/phase10 (for modified versions)
#   make reference     the 0.006 faces the phase 7 suite compares against (build/0.006)
#   make test          the release checks of 0.010 and of the intermediate 0.009
#   make shape-check   hb-shape --verify on both variable fonts (needs HarfBuzz utilities)
#   make specimens     the 0.010 specimens in specimens/0.010, drawn from build/0.010
#   make dist          the six release ZIPs and their SHA256SUMS in dist/v0.010 (not versioned)
#   make clean         remove everything in build/ except the pinned manifests
#
# Chain: 0.005 Regular (cubic master) -> 0.006 masters -> 0.007 experimental
# (sources/phase7) -> 0.007 (name table only) -> 0.009 (name table and
# head.fontRevision only) -> 0.010 masters (sources/phase10, checked against
# their generator) -> 0.010 experimental, NL edition and WOFF2 -> approved
# candidate (pinned manifest) -> 0.010 (name table only). Every step is checked
# against a pinned SHA-256 manifest, so any change to the sources stops
# `make fonts`: see README.md, "Modifying the typeface".
PYTHON ?= python3
PY := PYTHONPATH=scripts PYTHONDONTWRITEBYTECODE=1 $(PYTHON)

.DEFAULT_GOAL := fonts
.PHONY: fonts fonts-009 masters experimental reference test shape-check specimens dist clean

masters:
	$(PY) scripts/build_font.py
	$(PY) -m phase6.build
	$(PY) -m phase7.build
	$(PY) -m phase7.manifest

fonts-009: masters
	cd build/phase7 && sha256sum -c --quiet SHA256SUMS
	$(PY) -m phase7.release
	sha256sum -c --quiet build/0.007/SHA256SUMS
	$(PY) -m phase9k.licenses --check
	$(PY) -m phase9k.release
	$(PY) -m phase9k.consolidate
	sha256sum -c --quiet build/0.009/SHA256SUMS

experimental: fonts-009
	$(PY) -m phase10.build
	$(PY) -m phase10.nl

fonts: fonts-009
	$(PY) -m phase10.extend --check
	$(PY) -m phase10.build
	$(PY) -m phase10.nl
	$(PY) -c "from phase10.web import build; build()"
	$(PY) -m phase10.candidate
	$(PY) -m phase10.release
	sha256sum -c build/0.010/SHA256SUMS

reference: masters
	$(PY) -m phase6.release
	sha256sum -c --quiet build/0.006/SHA256SUMS

test: fonts reference
	PYTHONPATH=scripts:tests/phase7 PYTHONDONTWRITEBYTECODE=1 $(PYTHON) tests/public/check_release_009.py
	PYTHONPATH=scripts:tests/phase10 PYTHONDONTWRITEBYTECODE=1 $(PYTHON) tests/public/check_release_010.py

shape-check: fonts
	hb-shape --verify --variations=wght=537 build/0.010/variable/Sumi-eMono-Variable.ttf 'x<~~>y ~~~~> <=> |> $$a?->b Á ď Ș ẞ 0 O o ∅'
	hb-shape --verify --variations=wght=537 build/0.010/nl/variable/Sumi-eMonoNL-Variable.ttf 'x<~~>y ~~~~> <=> |> Á ď Ș ẞ 0 ∅'

specimens: fonts
	$(PY) -m specimens_010

dist: fonts
	$(PY) -m package_release
	$(PY) -m package_release --check
	cd dist/v0.010 && sha256sum -c SHA256SUMS

clean:
	find build -type f ! -name SHA256SUMS -delete
	find build -mindepth 1 -type d -empty -delete
