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

Source installation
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

Configurations
--------------

After installation, add DOCX output to an existing Sphinx project by enabling
the extension in ``conf.py``:

.. code-block:: python

   extensions = ['sphinxcontrib.docx']
   language = 'zh_CN'

If ``extensions`` already contains other extensions, append
``'sphinxcontrib.docx'`` to that list. Then build the document::

   python -m sphinx -b docx docs/source build/docx

Replace the source and output paths with those of your Sphinx project.
By default, the output filename is derived from the Sphinx project name.

To choose the filename and document properties, add to ``conf.py``:

.. code-block:: python

   docx_documents = [
       ('index', 'manual.docx', {
           'title': project,
           'creator': author,
           'subject': 'Project documentation',
       }, False),
   ]
   docx_pagebreak_before_file = 1
   docx_table_options = {'row_splittable': False}

The last tuple item controls whether only the root document's toctree is used.
Set it to ``False`` to include the root document's own content as well.
``project`` and ``author`` refer to your existing Sphinx configuration values.

The following settings control the document properties and layout.

**language**
  The existing Sphinx language configuration also sets the DOCX default text
  language and theme font language. For example, in ``conf.py``::

     language = 'zh_CN'

  Underscores are converted to hyphens for Word (``zh-CN``). Chinese, Japanese,
  and Korean update the East Asian language slot; Arabic, Persian, Hebrew,
  and Urdu update the bidirectional language slot. Other language slots and
  explicit language settings on individual styles or text are preserved.
  Missing default-language and theme-language elements are created as needed.
  A ``language`` property in ``docx_documents`` overrides the Sphinx language
  for that output document, including its default text and theme font language.
  Language settings select among the template's theme fonts; they do not
  install fonts or override explicitly assigned font names.

  The bundled template uses theme references instead of fixed Japanese fonts.
  Choose the document language in ``conf.py``; Word selects the corresponding
  East Asian fonts from the theme:

  .. list-table:: Default East Asian fonts
     :header-rows: 1

     * - ``language``
       - Heading font
       - Body font
     * - ``'zh_CN'``
       - SimHei (黑体)
       - SimSun (宋体)
     * - ``'zh_TW'``
       - PMingLiU (新細明體)
       - PMingLiU (新細明體)
     * - ``'ja'``
       - Yu Gothic Medium (游ゴシック Medium)
       - Yu Gothic Medium (游ゴシック Medium)
     * - ``'ko'``
       - Malgun Gothic (맑은 고딕)
       - Malgun Gothic (맑은 고딕)

  Latin headings use Arial and Latin body text uses Times New Roman. Code uses
  Consolas for Latin characters and the theme body font for East Asian text.
  These defaults target Windows Word; readers on other systems may need to
  install the fonts or use a custom ``docx_style`` with suitable theme fonts.
  The builder neither installs nor embeds fonts. Cover-control aliases and
  style names use English; language-specific font names remain in the theme
  so Japanese, Korean, and other scripts can still select their own fonts.

**docx_documents**
  This value determines how to group the document tree into docx files.
  It must be a list of tuples ``(startdocname, targetname, docproperties, toctree_only)``,
  where the items are:

  *startdocname*
    A string, that is the document name of the docx file master document.
  *targetname*
    A string, that is the file name of the docx file.
  *docproperties*
    A dictionary from a string to a value, that specified the document property.
    The detail is described on :doc:`docprops`.
  *toctree_only*
    If true, the contents of the *startdocname* document is not included in the
    output except the TOC tree.

**docx_style**
  The path to the style file.
  Relative path is taken as relative to the directory including ``conf.py``.
  If set to the empty string, default style files is used.
  Default: empty.

  To use a custom template, add to ``conf.py``:

  .. code-block:: python

     docx_style = 'custom_style.docx'

  To start from the bundled template in a source checkout, run from the
  repository root::

     python create_style_file.py

  Copy ``sphinxcontrib/docx/docx/style.docx`` beside ``conf.py`` and rename the
  copy to ``custom_style.docx``. Open it in Word and edit its styles. Keep the
  custom template separate from the generated bundled template. Explicit font
  choices in custom templates are preserved when setting the document language.
  See :doc:`customization` for more examples.

**docx_coverpage**
  If true, a cover page is inserted as the first page from the style file.
  If no cover page is found on the style file, no cover page is inserted.
  Default: ``True``.
**docx_pagebreak_before_section**
  The maximum section level, which a page break is inserted before sections with
  a level is less or equal to. Default: ``0`` (The level of top sections is 1,
  then no page break is inserted).
**docx_pagebreak_before_file**
  The maximum section level, which a page break is inserted before the first
  contents of each file in section level less than or equal to.
**docx_pagebreak_before_table_of_contents**
  The maximum section level, which a page break is inserted before each table of contents in section level less than or equal to.
  Default: ``-1`` (No page break is inserted).
**docx_pagebreak_after_table_of_contents**
  The maximum section level, which a page break is inserted after each table of
  contents in section level less than or equal to.
  Table of contents are inserted on the place corresponding to non-hidden toctrees.
  Default: ``0`` (Page breaks are inserted after the tables before the first section).
**docx_update_fields**
  If true, Office Word will ask to update fields in generated documents when the document is opened.
  This is useful when generated documents references some document properties.
  Default: ``False``.
**docx_table_options**
  A dictionary with table layout options.
  The following options are supported.
  These options enable to be overridden by each table options
  (see :ref:`class_based_customization_section`).

  *landscape_columns*
    The minimum number of table columns, which tables with the number of
    columns more than or equal to are allocated on landscape pages.
    If this number is ``0``, no tables are allocated on landscape pages.
    Default: ``0``.
  *in_single_page*
    If true, each table is arranged so as not to be divided into multiple pages as much as possible.
    Default: ``False``.
  *row_splittable*
    If false, a row **shall not** be arranged in multiple pages.
    Default: ``True``.
  *header_in_all_page*
    If true, table headers will be displayed on each page which the table is arranged in.
    If a table has no headers, this option is ignored.
    Default: ``False``.
**docx_style_names**
  A dictionary from a reStructuredText class name to a docx style name.
  The styles will be applied to characters or tables with the corresponding class names.
  The detail is described on :ref:`user_defined_styles_section`.
  Default:: empty.

Notes
-----

If a rubric directive is titled "Footnotes" or its localized equivalent,
sphinxcontrib-docx omits the heading, as Sphinx's LaTeX builder does
(see `Sphinx documentation`_).

.. _`Sphinx documentation`: https://www.sphinx-doc.org/en/master/usage/restructuredtext/directives.html#directive-rubric

Known limitations
-----------------

* Remote image URLs are not supported. Download images and reference local files.
* Vertical alignment options for inline images (``top``, ``middle``, and
  ``bottom``) are not supported.

