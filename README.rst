##################
sphinxcontrib-docx
##################

Sphinxcontrib-docx is an independently maintained fork of
`docxbuilder <https://github.com/amedama41/docxbuilder>`_ 1.2.0.
It builds DOCX documents with language-aware default fonts and template fixes.
The Sphinx extension name is ``sphinxcontrib.docx``.
The implementation and bundled templates live under ``sphinxcontrib.docx``.
When migrating from upstream, replace ``docxbuilder`` imports with
``sphinxcontrib.docx`` and update ``extensions`` accordingly.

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

Add 'sphinxcontrib.docx' to ``extensions`` configuration of **conf.py**:

.. code:: python

   extensions = ['sphinxcontrib.docx']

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
(The default style is ``sphinxcontrib/docx/docx/style.docx``).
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

Preview the HTML documentation with automatic rebuilds and browser reloads::

   make docs-live PYTHON=.venv/bin/python

Open http://127.0.0.1:8000 and edit files in ``docs/source``.
Press Ctrl+C to stop the preview server.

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

Release preparation
===================

This fork is published as ``sphinxcontrib-docx``, with ``extensions`` set to
``sphinxcontrib.docx``. The package no longer provides ``docxbuilder`` imports.
The PyPI project name must be available to your account; a public name lookup
cannot guarantee that PyPI will allow registration.

Before a release, update the version in ``setup.py`` and ``docs/source/conf.py``,
commit the intended changes, then run ``make changelog``.
Review the generated ``CHANGELOG.rst`` before publishing.
Keep the upstream copyright notices and bundled third-party license files.
The CI workflow builds and tests packages but does not upload them.

Use a fresh directory for each release so old distributions cannot be uploaded
by accident. For the initial 0.1.0 release::

   .venv/bin/python -m pip install -r requirements-dev.txt
   make test PYTHON=.venv/bin/python
   make typecheck PYTHON=.venv/bin/python
   make check-style PYTHON=.venv/bin/python
   make dist PYTHON=.venv/bin/python DISTDIR=dist/release-0.1.0
   make check-dist PYTHON=.venv/bin/python DISTDIR=dist/release-0.1.0

``make dist`` uses an isolated PEP 517 build: it creates a source archive and
builds the wheel from that archive, exercising the packaged template generator.
``make check-dist`` checks existing artifacts without rebuilding them.

Test installation from the wheel, including optional math support::

   python3 -m venv .venv/release-smoke
   for wheel in dist/release-0.1.0/*.whl; do
     .venv/release-smoke/bin/python -m pip install "${wheel}[math]"
   done
   .venv/release-smoke/bin/python -I tests/smoke_install.py

The ``-I`` flag prevents the checkout and ``PYTHONPATH`` from masking missing
files in the installed package. The smoke test checks the bundled template,
pictures, code, math, and Chinese language settings. Normal DOCX generation
does not need Graphviz; documents containing Graphviz directives require the
system ``dot`` executable separately.

Create PyPI and TestPyPI accounts as needed, verify the email addresses, enable
2FA, and confirm project ownership. For manual Twine uploads, use API tokens
through its interactive prompt or your credential manager; do not commit
credentials. PyPI and TestPyPI are separate services with separate credentials.
See `PyPI publishing <https://docs.pypi.org/publishing/publishing-to-pypi/>`_
and `TestPyPI <https://packaging.python.org/en/latest/guides/using-testpypi/>`_.

First upload the reviewed artifacts to TestPyPI::

   make upload-testpypi PYTHON=.venv/bin/python DISTDIR=dist/release-0.1.0

Check the project description and installation there. After reviewing the same
artifacts, explicitly upload them to PyPI::

   make upload PYTHON=.venv/bin/python DISTDIR=dist/release-0.1.0

The upload targets validate existing files and neither clean nor rebuild them.
Do not reuse a published version or replace the files after validation. Bump the
version and use a new release directory for subsequent releases. If automated
publishing is added later, prefer PyPI Trusted Publishing over a stored API token;
it requires configuring the exact GitHub workflow and publishing environment in
PyPI before that workflow can upload.

Changelog and commit messages
============================

Use Conventional Commits: ``type(scope): description``. Common types are
``feat``, ``fix``, ``docs``, ``refactor``, ``test``, ``build``, ``ci``, and ``chore``.
The scope is optional. Mark incompatible changes with ``!`` and describe them
in a ``BREAKING CHANGE:`` footer. Keep signoffs and signed commits.

Generate the fork changelog after committing changes::

   make changelog

This uses ``.venv/bin/git-cliff`` and ``cliff.toml`` to generate reStructuredText.
Only commits after the upstream baseline ``eaeb610`` are included; that fixed
baseline does not move when branches change. Non-conventional messages and
unknown commit types cause generation to fail. Use ``vX.Y.Z`` release tags.
To preview a release heading, run::

   .venv/bin/git-cliff --config cliff.toml eaeb610..HEAD --tag v0.1.0

``CHANGELOG-legacy.rst`` preserves the previous hand-written history unchanged,
including the initial fork preparation notes. Do not regenerate or edit it.
