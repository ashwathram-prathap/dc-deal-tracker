PYTHON := .venv/bin/python

.PHONY: check sources geocode tags build briefs audit

check:
	$(PYTHON) -m scripts.validate
	$(PYTHON) -m pytest -q

sources:
	$(PYTHON) -m scripts.check_sources

geocode:
	$(PYTHON) -m scripts.geocode

tags:
	$(PYTHON) -m scripts.tag

# Summary validation stops the build before exporting inconsistent inputs.
build:
	$(PYTHON) -m scripts.summary
	$(PYTHON) -m scripts.build_site
	$(PYTHON) -m scripts.export_xlsx
	$(PYTHON) -m scripts.brief
	$(PYTHON) -m scripts.company_briefs
	$(PYTHON) -m scripts.demo

briefs:
	$(PYTHON) -m scripts.summary
	$(PYTHON) -m scripts.company_briefs

audit:
	$(PYTHON) -m scripts.audit
