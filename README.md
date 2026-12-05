[![Tests](https://github.com/qiujiandong/sphinxcontrib-docx/actions/workflows/tests.yml/badge.svg?branch=develop)](https://github.com/qiujiandong/sphinxcontrib-docx/actions/workflows/tests.yml)
[![Documentation](https://github.com/qiujiandong/sphinxcontrib-docx/actions/workflows/docs.yml/badge.svg?branch=main)](https://qiujiandong.github.io/sphinxcontrib-docx/)
[![PyPI](https://img.shields.io/pypi/v/sphinxcontrib-docx)](https://pypi.org/project/sphinxcontrib-docx/)
[![Python](https://img.shields.io/badge/Python-%3E%3D3.11-blue?logo=python&logoColor=white)](https://github.com/qiujiandong/sphinxcontrib-docx/blob/develop/setup.py)
[![Sphinx](https://img.shields.io/badge/Sphinx-%3E%3D4.2.0-blue?logo=sphinx&logoColor=white)](https://www.sphinx-doc.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/qiujiandong/sphinxcontrib-docx/blob/develop/LICENSE)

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
system `dot` executable; see the [Graphviz installation downloads](https://graphviz.org/download/).
Normal DOCX generation does not require it.

## Installation

```bash
python -m pip install sphinxcontrib-docx
```

For formula conversion, install the optional dependencies:

```bash
python -m pip install 'sphinxcontrib-docx[math]'
```

## Quick start

Create a ready-to-build example project:

```bash
sphinx-docx-quickstart demo
python -m sphinx -b docx demo/source demo/build/docx
```

Open `demo/build/docx/preview.docx` in Word or another DOCX viewer.
Edit `demo/source/index.rst` and repeat the build command to preview changes.
The sample includes formatted text, lists, a table, and code.

The initializer accepts `--project`, `--author`, and `--language` (default: `en`).
It uses the bundled template and refuses to modify a nonempty directory.

For existing projects, language and font settings, and custom templates, see
[Configurations](https://qiujiandong.github.io/sphinxcontrib-docx/configurations.html).

## Known limitations

* Remote image URLs are not supported; download images and use local paths.
* Vertical alignment options for inline images are not supported.
* Fonts and final pagination depend on the application used to open the DOCX.

## Development

See the [development guide](https://qiujiandong.github.io/sphinxcontrib-docx/develop.html)
for environment setup, checks, live documentation preview, template maintenance,
commit conventions, and release procedures.

## Contributing

Issues and pull requests are welcome! [Open an issue](https://github.com/qiujiandong/sphinxcontrib-docx/issues)
to report a bug or suggest an improvement. Please target the **`develop` branch**
when opening a pull request.

## License and maintenance

MIT License. Original copyright notices and third-party licenses are retained.

* Original author: amedama41.
* Fork maintainer: Jiandong Qiu <qiujiandong1998@gmail.com>.
