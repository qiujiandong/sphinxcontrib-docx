"""Create a minimal Sphinx project for previewing DOCX output."""
import argparse
from pathlib import Path
import shlex
import subprocess
import sys


INDEX = '''DOCX preview
============

Hello, DOCX! Edit ``source/index.rst`` and rebuild to preview your changes.

Text and lists
--------------

This document includes **bold text**, *emphasis*, and ``inline code``.

* A bullet list item.
* Another item to preview spacing and fonts.

Table
-----

.. list-table:: Example table
   :header-rows: 1

   * - Feature
     - Example
   * - Language
     - 中文、日本語、한국어
   * - Output
     - Word document

Code
----

.. code-block:: python

   print("Hello, DOCX!")
'''


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', nargs='?', default='.',
                        help='new or empty project directory (default: current directory)')
    parser.add_argument('--project', default='DOCX Preview', help='project title')
    parser.add_argument('--author', default='', help='document author')
    parser.add_argument('--language', default='en', help='Sphinx language, such as zh_CN')
    args = parser.parse_args(argv)
    target = Path(args.directory).resolve()
    try:
        if target.exists() and (not target.is_dir() or any(target.iterdir())):
            parser.error('the target must be a new or empty directory')
        source = target / 'source'
        source.mkdir(parents=True)
        config = (
            f'project = {args.project!r}\n'
            f'author = {args.author!r}\n'
            f'language = {args.language!r}\n'
            "extensions = ['sphinxcontrib.docx']\n"
            "master_doc = 'index'\n"
            "docx_documents = [\n"
            "    ('index', 'preview.docx', {'title': project, 'creator': author}, False),\n"
            "]\n"
        )
        (source / 'conf.py').write_text(config, encoding='utf-8')
        (source / 'index.rst').write_text(INDEX, encoding='utf-8')
    except OSError as error:
        parser.exit(1, f'Could not create project: {error}\n')

    output = target / 'build' / 'docx'
    command = [sys.executable, '-m', 'sphinx', '-b', 'docx', str(source), str(output)]
    # Print a command suitable for the platform's shell, including paths with spaces.
    formatted = subprocess.list2cmdline(command) if sys.platform == 'win32' else shlex.join(command)
    print(f'Created project: {target}\n\nBuild with:\n  {formatted}')
    print(f'\nThen open: {output / "preview.docx"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
