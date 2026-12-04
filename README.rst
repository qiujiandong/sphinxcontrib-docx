##################
sphinxcontrib-docx
##################

Sphinxcontrib-docx is an independently maintained fork of
`docxbuilder <https://github.com/amedama41/docxbuilder>`_ 1.2.0.
It builds DOCX documents with language-aware default fonts and template fixes.
The Python module and Sphinx extension name remain ``docxbuilder``.
Install this distribution instead of the original ``docxbuilder`` package;
they provide the same import paths and must not be installed together.

.. note::

   This extension is developed based on `sphinx-docxbuilder`_. Though,
   there is no compatibility between these extensions.

.. _`sphinx-docxbuilder`: https://bitbucket.org/haraisao/sphinx-docxbuilder/

************
Requirements
************

:Python: 3.10 or later (CI covers 3.10 through 3.13)
:Sphinx: 7.4.7 or later in the 7.x series

*******
Install
*******

Use pip::

   pip install sphinxcontrib-docx

*****
Usage
*****

Add 'docxbuilder' to ``extensions`` configuration of **conf.py**:

.. code:: python

   extensions = ['docxbuilder']

and build your documents::

   make docx

You can control the generated document by adding configurations into ``conf.py``:

.. code:: python

   docx_documents = [
       ('index', 'docxbuilder.docx', {
            'title': project,
            'creator': author,
            'subject': 'A manual of docxbuilder',
        }, True),
   ]
   docx_style = 'path/to/custom_style.docx'
   docx_pagebreak_before_section = 1

For more details, see `the documentation source <https://github.com/qiujiandong/sphinxcontrib-docx/tree/develop/docs/source>`_.

Style file
==========

Generated docx file's design is customized by a style file
(The default style is ``docxbuilder/docx/style.docx``).
The style file is a docx file, which defines some paragraph,
character, and table styles.

The below lists shows typical styles.

Character styles:

* Emphasis
* Strong
* Literal
* Hyperlink
* Footnote Reference

Paragraph styles:

* Body Text
* Footnote Text
* Definition Term
* Literal Block
* Image Caption, Table Caution, Literal Caption
* Heading 1, Heading 2, ..., Heading *N*
* TOC Heading
* toc 1, toc 2, ..., toc *N*
* List Bullet
* List Number

Table styles:

* Table
* Field List
* Admonition Note

****
TODO
****

- Support math role and directive.
- Support tabular_col_spec directive.
- Support URL path for images.

*******
Licence
*******

MIT Licence


Development checks
==================

The regression suite uses Python 3.10 or later and Sphinx 7.4.7.
CI runs it on Python 3.10 through 3.13. Other Sphinx major versions are
not supported by this release.

Set up an isolated environment and run the checks::

   python -m venv .venv
   .venv/bin/python -m pip install -r requirements-dev.txt
   make test PYTHON=.venv/bin/python
   make typecheck PYTHON=.venv/bin/python

``make test`` runs local checks only. To publish a test release, use
``make upload-testpypi``.

Pyright uses the project-local ``.venv`` through ``pyrightconfig.json``.
Development dependencies include lxml type declarations and the optional math
converters so imports can be checked without disabling diagnostics.

Format the bundled DOCX template XML and relationship files::

   make format-style PYTHON=.venv/bin/python

Check their formatting without changing files::

   make check-style PYTHON=.venv/bin/python

The script recursively processes ``style_file/docx`` (including ``.rels``),
uses two-space indentation and UTF-8 with a final newline, and skips binary
assets. Check mode exits with status 1 for formatting differences or errors.
Formatting preserves Word text whitespace and checks XML content before
replacing each file; files whose content would change are reported and left
untouched. This checks XML syntax and formatting, not the OOXML schema.

After formatting, rebuild ``style.docx`` with
``.venv/bin/python create_style_file.py``.
