PYTHON ?= python

dist:
	$(PYTHON) setup.py sdist
	$(PYTHON) setup.py bdist_wheel --universal

clean:
	-rm -rf docxbuilder/docx/style.docx build/ dist/ *.egg-info

update_style_file:
	$(PYTHON) create_style_file.py
	(cd style_file; make docx)
	mv style_file/build/docx/style.docx docxbuilder/docx/style.docx
	(cd style_file; make docx)
	unzip style_file/build/docx/style.docx -d style_file/docx

upload: clean dist
	$(PYTHON) -m twine upload --repository pypi dist/*

test:
	$(PYTHON) -m unittest discover -s tests -v

typecheck:
	$(PYTHON) -m pyright

format-style:
	$(PYTHON) format_style_xml.py

check-style:
	$(PYTHON) format_style_xml.py --check

upload-testpypi: clean dist
	$(PYTHON) -m twine upload --repository testpypi dist/*

.PHONY: dist clean upload test typecheck format-style check-style upload-testpypi
