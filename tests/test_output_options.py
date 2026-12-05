from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from lxml import etree

from create_style_file import create_style_file


NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}


class OutputOptionsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        create_style_file()

    def build(self, files, config=''):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        source = root / 'source'
        source.mkdir()
        (source / 'conf.py').write_text(
            "extensions = ['sphinxcontrib.docx']\nproject = 'Options'\n"
            "docx_coverpage = False\n" + config, encoding='utf-8')
        for name, text in files.items():
            (source / name).write_text(text, encoding='utf-8')
        result = subprocess.run(
            [sys.executable, '-m', 'sphinx', '-b', 'docx', '-W',
             str(source), str(root / 'out')], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        documents = {}
        for path in (root / 'out').glob('*.docx'):
            with zipfile.ZipFile(path) as output:
                documents[path.name] = etree.fromstring(output.read('word/document.xml'))
        return documents

    def test_hide_section_numbers_in_headings_and_toc(self):
        files = {
            'index.rst': 'Root\n====\n\n.. toctree::\n   :numbered:\n\n   child\n',
            'child.rst': 'Child\n=====\n\nSection\n-------\n\nText.\n',
        }
        for option, heading, section in [('', '1 Child', '1.1 Section'),
                                         ('docx_hide_section_numbers = True\n', 'Child', 'Section')]:
            with self.subTest(option=option):
                document = self.build(files, option)['Options.docx']
                headings = document.xpath('//w:p[starts-with(w:pPr/w:pStyle/@w:val, "Heading")]', namespaces=NS)
                texts = [''.join(p.xpath('.//w:t/text()', namespaces=NS)) for p in headings]
                self.assertIn(heading, texts)
                self.assertIn(section, texts)
                links = document.xpath('//w:hyperlink', namespaces=NS)
                texts = [p.xpath('string(w:r[1]/w:t)', namespaces=NS) for p in links]
                self.assertIn(heading, texts)
                self.assertIn(section, texts)

    def test_hide_subtoctrees_uses_each_output_root(self):
        files = {
            'index.rst': 'Root\n====\n\n.. toctree::\n   :caption: Root contents\n\n   child\n',
            'child.rst': 'Child\n=====\n\n.. toctree::\n   :caption: Child contents\n\n   grand\n',
            'grand.rst': 'Grand\n=====\n\n.. toctree::\n   :caption: Grand contents\n\n   leaf\n',
            'leaf.rst': 'Leaf\n====\n\nLEAF_BODY\n',
        }
        for hide in (False, True):
            for toc_only in (False, True):
                with self.subTest(hide=hide, toc_only=toc_only):
                    config = (
                        f'docx_hide_subtoctrees = {hide!r}\n'
                        'docx_documents = [("index", "main.docx", {}, False), '
                        f'("child", "child.docx", {{}}, {toc_only!r})]\n')
                    documents = self.build(files, config)
                    for name, root_caption, count in [('main.docx', 'Root contents', 3),
                                                       ('child.docx', 'Child contents', 2)]:
                        document = documents[name]
                        captions = document.xpath('//w:sdtContent/w:p[1]/w:r/w:t/text()', namespaces=NS)
                        self.assertIn(root_caption, captions)
                        self.assertEqual(len(captions), 1 if hide else count)
                        self.assertIn('LEAF_BODY', document.xpath('//w:t/text()', namespaces=NS))
