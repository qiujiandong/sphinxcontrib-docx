import tempfile
import unittest
import zipfile
from pathlib import Path

from lxml import etree
from sphinx.application import Sphinx

from create_style_file import create_style_file


class BuildTests(unittest.TestCase):
    def test_docx_contains_root_and_child_text(self):
        create_style_file()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'source'
            source.mkdir()
            (source / 'conf.py').write_text("extensions = ['docxbuilder']\nproject = 'Smoke'\n")
            (source / 'index.rst').write_text('Root title\n==========\n\nRoot content.\n\n.. toctree::\n\n   child\n')
            (source / 'child.rst').write_text('Child title\n===========\n\nChild content.\n')
            app = Sphinx(str(source), str(source), str(root / 'out'),
                         str(root / 'cache'), 'docx', status=None, warningiserror=True)
            app.build()
            self.assertEqual(app.statuscode, 0)
            with zipfile.ZipFile(root / 'out' / 'Smoke.docx') as document:
                self.assertIsNone(document.testzip())
                xml = etree.fromstring(document.read('word/document.xml'))
                text = ''.join(xml.itertext())
                self.assertIn('Root content.', text)
                self.assertIn('Child content.', text)
