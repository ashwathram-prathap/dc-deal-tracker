PYTHON := .venv/bin/python

.PHONY: check sources geocode tags build audit

check:
	$(PYTHON) -m scripts.validate
	$(PYTHON) -m pytest -q

sources:
	$(PYTHON) -m scripts.check_sources

geocode:
	$(PYTHON) -m scripts.geocode

tags:
	$(PYTHON) -m scripts.tag

# M3 will supply these modules; do not imply that outputs already exist.
build:
	$(PYTHON) -m scripts.summary
	$(PYTHON) -m scripts.build_site
	$(PYTHON) -m scripts.export_xlsx
	$(PYTHON) -m scripts.brief

audit:
	$(PYTHON) -m scripts.audit
