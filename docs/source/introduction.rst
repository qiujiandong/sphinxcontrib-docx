Introduction
============

Docxbuilder is a builder extension for `Sphinx`_.
This builder enables to generate a Office OpenXML (OOXML) document with "docx" file extension.
The generation does not needs Office World.

.. note::

   The upstream docxbuilder project was developed based on `sphinx-docxbuilder`_.
   These two upstream projects are not compatible with each other.
   Sphinxcontrib-docx is an independently maintained fork of docxbuilder.

.. _`Sphinx`: http://www.sphinx-doc.org/en/master/
.. _`sphinx-docxbuilder`: https://bitbucket.org/haraisao/sphinx-docxbuilder/

Getting Started
---------------

Python 3.11 or later is recommended. Install the package::

   python -m pip install sphinxcontrib-docx

For formula conversion, install ``sphinxcontrib-docx[math]``.

Create and build a preview project::

   sphinx-docx-quickstart demo
   python -m sphinx -b docx demo/source demo/build/docx

Open ``demo/build/docx/preview.docx`` in Word or another DOCX viewer.
The sample includes formatted text, lists, a table, and code. Edit
``demo/source/index.rst`` and repeat the build command to preview your changes.

The initializer accepts ``--project``, ``--author``, and ``--language``
(default: ``en``). Choose a new or empty target directory. To invoke the
initializer as a Python module, run::

   python -m sphinxcontrib.docx.quickstart demo

Source Installation
~~~~~~~~~~~~~~~~~~~

Install the development version from a checkout in a virtual environment::

   git clone --branch develop https://github.com/qiujiandong/sphinxcontrib-docx.git
   cd sphinxcontrib-docx
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install .

For formula conversion from a checkout, use ``python -m pip install '.[math]'``.
These commands use a POSIX shell. On Windows, use
``.venv\Scripts\python.exe`` for Python commands after creating the environment
and invoke the initializer with ``python -m sphinxcontrib.docx.quickstart``.

Notes and Limitations
---------------------

* Rubric headings titled "Footnotes" or its localized equivalent are omitted,
  as in Sphinx's LaTeX builder (see `Sphinx documentation`_).
* Remote image URLs are not supported. Download images and reference local files.
* Vertical alignment options for inline images (``top``, ``middle``, and
  ``bottom``) are not supported.

.. _`Sphinx documentation`: https://www.sphinx-doc.org/en/master/usage/restructuredtext/directives.html#directive-rubric

