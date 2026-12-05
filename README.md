# sphinxcontrib-docx

Generate Word documents from Sphinx documentation, without requiring Microsoft
Word during the build.

> [!NOTE]
> This project is an independently maintained fork of
> [docxbuilder](https://github.com/amedama41/docxbuilder) 1.2.0, originally
> written by amedama41. Jiandong Qiu maintains this fork to continue development,
> fix bugs, and improve compatibility with supported Python and Sphinx versions.

## Features

* Generate DOCX documents with headings, tables, images, code blocks,
  cross-references, footnotes, and a table of contents.
* Customize document styles and cover pages with a Word template.
* Set the document language through Sphinx's `language` configuration.
* Use language-aware theme fonts for Chinese, Japanese, and Korean documents.
* Convert mathematical expressions with the optional `math` dependencies.

## Requirements

* Python 3.11 or later is recommended. Python 3.10 reached end of life on
  2026-10-01 and is no longer considered for compatibility testing. See the
  [Python version status](https://devguide.python.org/versions/).
* Sphinx 4.2.0 or later. Earlier versions may work but are not supported or guaranteed.
* Runtime dependencies: Sphinx, lxml, and Pillow.

Graphviz is optional. Documents containing Graphviz directives require the
system `dot` executable. Normal DOCX generation does not require it.

## Installation

To install the current development version from a checkout:

```bash
git clone --branch develop https://github.com/qiujiandong/sphinxcontrib-docx.git
cd sphinxcontrib-docx
python -m venv .venv
.venv/bin/python -m pip install .
```

For formula conversion, install the optional dependencies:

```bash
.venv/bin/python -m pip install '.[math]'
```

Once a release is available on PyPI, it can be installed with
`pip install sphinxcontrib-docx` or `pip install 'sphinxcontrib-docx[math]'`.

The commands below use a POSIX shell. On Windows, use
`.venv\Scripts\python.exe` instead of `.venv/bin/python`.

## Quick start

Add the extension to your Sphinx project's `conf.py`:

```python
extensions = ['sphinxcontrib.docx']
language = 'zh_CN'
```

Build the document:

```bash
.venv/bin/python -m sphinx -b docx docs/source build/docx
```

Replace the source and output paths with those of your Sphinx project.
By default, the output filename is derived from the Sphinx project name.

To choose the filename and document properties, add:

```python
docx_documents = [
    ('index', 'manual.docx', {
        'title': project,
        'creator': author,
        'subject': 'Project documentation',
    }, False),
]
docx_pagebreak_before_file = 1
docx_table_options = {'row_splittable': False}
```

The last tuple item controls whether only the root document's toctree is used.
Set it to `False` to include the root document's own content as well.

## Language and fonts

Set `language` in `conf.py` to configure the generated document's default
text language and theme language. Underscores are normalized for Word:
`zh_CN` becomes `zh-CN`. A `language` property in `docx_documents` can
override the language for an individual output document.

The bundled template provides these East Asian theme fonts:

| Language | Headings | Body text |
| --- | --- | --- |
| `zh_CN` | SimHei | SimSun |
| `zh_TW` | PMingLiU | PMingLiU |
| `ja` | Yu Gothic Medium | Yu Gothic Medium |
| `ko` | Malgun Gothic | Malgun Gothic |

Latin headings use Arial, body text uses Times New Roman, and code uses
Consolas. These defaults target Windows Word. Fonts are neither installed nor
embedded by the builder; other systems may substitute available fonts.
Explicit font choices in custom templates are preserved.

## Custom templates

Set a template path relative to `conf.py`:

```python
docx_style = 'custom_style.docx'
```

To start from the bundled template in a source checkout:

```bash
.venv/bin/python create_style_file.py
```

Copy `sphinxcontrib/docx/docx/style.docx` beside `conf.py`, rename the copy,
and edit its styles in Word. Keep custom templates separate from the generated
bundled template.

For the complete configuration reference and customization examples, see the
[documentation source](https://github.com/qiujiandong/sphinxcontrib-docx/tree/develop/docs/source).

## Known limitations

* Remote image URLs are not supported; download images and use local paths.
* Vertical alignment options for inline images are not supported.
* Fonts and final pagination depend on the application used to open the DOCX.

## Development

See the [development guide](https://github.com/qiujiandong/sphinxcontrib-docx/blob/develop/CONTRIBUTING.md)
for environment setup, checks, live documentation preview, template maintenance,
commit conventions, and release procedures.

## License and maintenance

MIT License. Original copyright notices and third-party licenses are retained.

* Original author: amedama41.
* Fork maintainer: Jiandong Qiu <qiujiandong1998@gmail.com>.
* [Report an issue](https://github.com/qiujiandong/sphinxcontrib-docx/issues).
