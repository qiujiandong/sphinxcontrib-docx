PYTHON ?= python
DISTDIR ?= dist/release
GIT_CLIFF ?= .venv/bin/git-cliff
CHANGELOG_BASE := eaeb610

dist:
	$(PYTHON) -m build --outdir $(DISTDIR)

check-dist:
	$(PYTHON) -m twine check --strict $(DISTDIR)/*.whl $(DISTDIR)/*.tar.gz

clean:
	-rm -rf sphinxcontrib/docx/docx/style.docx build/ dist/ *.egg-info

update_style_file:
	$(PYTHON) create_style_file.py
	(cd style_file; make docx)
	mv style_file/build/docx/style.docx sphinxcontrib/docx/docx/style.docx
	(cd style_file; make docx)
	unzip style_file/build/docx/style.docx -d style_file/docx

upload: check-dist
	$(PYTHON) -m twine upload --repository pypi $(DISTDIR)/*.whl $(DISTDIR)/*.tar.gz

test:
	$(PYTHON) -m unittest discover -s tests -v

changelog:
	$(GIT_CLIFF) --config cliff.toml $(CHANGELOG_BASE)..HEAD --output CHANGELOG.rst

docs-live:
	$(PYTHON) -m sphinx_autobuild docs/source build/live-html

typecheck:
	$(PYTHON) -m pyright

format-style:
	$(PYTHON) format_style_xml.py

check-style:
	$(PYTHON) format_style_xml.py --check

upload-testpypi: check-dist
	$(PYTHON) -m twine upload --repository testpypi $(DISTDIR)/*.whl $(DISTDIR)/*.tar.gz

.PHONY: changelog docs-live dist check-dist clean upload test typecheck format-style check-style upload-testpypi
