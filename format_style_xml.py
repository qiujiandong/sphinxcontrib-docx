"""Format the XML parts of the bundled DOCX template."""
import argparse
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
from xml.parsers.expat import ExpatError

from lxml import etree
from xmlformatter import Formatter


STYLE_DIRECTORY = Path(__file__).resolve().parent / 'style_file' / 'docx'


def normalized_xml(contents):
    parser = etree.XMLParser(remove_blank_text=True, resolve_entities=False, no_network=True)
    return etree.tostring(etree.fromstring(contents, parser), method='c14n')


def format_style_xml(directory, check=False):
    formatter = Formatter(
        indent=2, selfclose=True, correct=False, preserve_attributes=True,
        preserve=['w:t', 'a:t', 'm:t', 'w:instrText', 'w:delText'],
        encoding_output='UTF-8', eof_newline=True)
    files = sorted(path for path in directory.rglob('*')
                   if path.is_file() and path.name.lower().endswith(('.xml', '.rels')))
    if not files:
        print(f'No XML or .rels files found in {directory}', file=sys.stderr)
        return 1
    failed = False
    for path in files:
        try:
            original = path.read_bytes()
            formatted = formatter.format_string(original)
            if normalized_xml(original) != normalized_xml(formatted):
                raise ValueError('formatter changed XML content; file left unchanged')
            if original == formatted:
                continue
            if check:
                print(f'Needs formatting: {path}')
                failed = True
                continue
            with NamedTemporaryFile(dir=path.parent, prefix=path.name + '.', delete=False) as temp:
                temporary = Path(temp.name)
            try:
                temporary.write_bytes(formatted)
                temporary.chmod(path.stat().st_mode)
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)
            print(f'Formatted: {path}')
        except (OSError, ExpatError, etree.Error, ValueError) as error:
            print(f'{path}: {error}', file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true',
                        help='check formatting without changing files (exit 1 on differences or errors)')
    arguments = parser.parse_args()
    sys.exit(format_style_xml(STYLE_DIRECTORY, check=arguments.check))
