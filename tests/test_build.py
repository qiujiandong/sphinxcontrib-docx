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
            (source / 'conf.py').write_text("extensions = ['sphinxcontrib.docx']\nproject = 'Smoke'\nlanguage = 'zh_CN'\ndocx_documents = [('index', 'Smoke.docx', {}, False), ('index', 'Override.docx', {'language': 'en_US'}, False)]\n")
            (source / 'index.rst').write_text('Root title\n==========\n\nRoot content.\n\nOne [#note]_ and again [#note]_. Another [#other]_.\n\n.. [#note] Repeated footnote body.\n.. [#other] Other footnote body.\n\n.. toctree::\n\n   child\n')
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
                namespaces = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
                references = xml.xpath('//w:footnoteReference/@w:id', namespaces=namespaces)
                self.assertEqual(len(references), 3)
                self.assertEqual(references[0], references[1])
                self.assertNotEqual(references[0], references[2])
                footnotes = etree.fromstring(document.read('word/footnotes.xml'))
                bodies = [''.join(note.itertext()) for note in footnotes]
                self.assertEqual(sum('Repeated footnote body.' in body for body in bodies), 1)
                self.assertEqual(sum('Other footnote body.' in body for body in bodies), 1)
                styles = etree.fromstring(document.read('word/styles.xml'))
                settings = etree.fromstring(document.read('word/settings.xml'))
                core = etree.fromstring(document.read('docProps/core.xml'))
                self.assertEqual(styles.xpath(
                    'string(w:docDefaults/w:rPrDefault/w:rPr/w:lang/@w:eastAsia)',
                    namespaces=namespaces), 'zh-CN')
                self.assertEqual(settings.xpath('string(w:themeFontLang/@w:eastAsia)',
                                                namespaces=namespaces), 'zh-CN')
                self.assertEqual(core.find('{http://purl.org/dc/elements/1.1/}language').text,
                                 'zh-CN')
            with zipfile.ZipFile(root / 'out' / 'Override.docx') as document:
                styles = etree.fromstring(document.read('word/styles.xml'))
                settings = etree.fromstring(document.read('word/settings.xml'))
                core = etree.fromstring(document.read('docProps/core.xml'))
                self.assertEqual(styles.xpath(
                    'string(w:docDefaults/w:rPrDefault/w:rPr/w:lang/@w:val)',
                    namespaces=namespaces), 'en-US')
                self.assertEqual(settings.xpath('string(w:themeFontLang/@w:val)',
                                                namespaces=namespaces), 'en-US')
                self.assertEqual(core.find('{http://purl.org/dc/elements/1.1/}language').text,
                                 'en-US')
