from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from lxml import etree

from create_style_file import create_style_file


NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W = '{' + NS['w'] + '}'


class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        create_style_file()

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        with zipfile.ZipFile('sphinxcontrib/docx/docx/style.docx') as template:
            self.parts = {name: template.read(name) for name in template.namelist()}
        self.styles = etree.fromstring(self.parts['word/styles.xml'])

    def style(self, name):
        return self.styles.xpath('w:style[w:name/@w:val=$name]', namespaces=NS, name=name)[0]

    def build(self, rst):
        self.parts['word/styles.xml'] = etree.tostring(self.styles)
        with zipfile.ZipFile(self.root / 'style.docx', 'w') as template:
            for name, data in self.parts.items():
                template.writestr(name, data)
        source = self.root / 'source'
        source.mkdir()
        (source / 'conf.py').write_text(
            "extensions = ['sphinxcontrib.docx']\nproject = 'Layout'\n"
            "docx_coverpage = False\ndocx_style = '../style.docx'\n"
            "pygments_style = 'default'\n", encoding='utf-8')
        (source / 'index.rst').write_text('Layout\n======\n\n' + rst, encoding='utf-8')
        result = subprocess.run(
            [sys.executable, '-m', 'sphinx', '-b', 'docx', '-W', str(source), str(self.root / 'out')],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with zipfile.ZipFile(self.root / 'out' / 'Layout.docx') as output:
            return etree.fromstring(output.read('word/document.xml'))

    def test_style_indent_is_added_once_to_paragraph_and_code_contexts(self):
        base = etree.SubElement(self.styles, W + 'style', {W + 'type': 'paragraph', W + 'styleId': 'IndentedBase'})
        etree.SubElement(base, W + 'name', {W + 'val': 'Indented Base'})
        etree.SubElement(etree.SubElement(base, W + 'pPr'), W + 'ind', {W + 'left': '360'})
        body = self.style('Body Text')
        body.find(W + 'basedOn').set(W + 'val', 'IndentedBase')
        body_properties = body.find(W + 'pPr')
        if body_properties is not None:
            for indent in list(body_properties.findall(W + 'ind')):
                body_properties.remove(indent)
        code = self.style('Literal Block')
        properties = code.find(W + 'pPr')
        etree.SubElement(properties, W + 'ind', {W + 'left': '720'})
        document = self.build('''BODY_MARKER

    QUOTE_MARKER

1. NUMBER_MARKER

.. code-block:: python

   print("CODE_MARKER")

.. code-block:: python
   :linenos:

   print("LINENO_MARKER")

A paragraph separating the code blocks.

    QUOTED_CONTEXT

    .. code-block:: python

       print("QUOTED_CODE_MARKER")

.. parsed-literal::

   *PARSED_MARKER*

.. list-table::

   * - CELL_MARKER
''')
        for marker, left in [('BODY_MARKER', '360'), ('QUOTE_MARKER', '840'),
                             ('NUMBER_MARKER', '480'), ('CODE_MARKER', '720'),
                             ('LINENO_MARKER', '0'), ('QUOTED_CODE_MARKER', '1200'),
                             ('PARSED_MARKER', '720'), ('CELL_MARKER', '0')]:
            with self.subTest(marker=marker):
                paragraph = document.xpath('//w:p[contains(string(.), $text)]', namespaces=NS, text=marker)[0]
                self.assertEqual(paragraph.xpath('string(w:pPr/w:ind/@w:left)', namespaces=NS), left)
                if marker == 'LINENO_MARKER':
                    self.assertEqual(paragraph.xpath('string(ancestor::w:tbl[1]/w:tblPr/w:tblInd/@w:w)', namespaces=NS), '720')

    def test_fixed_layout_applies_only_to_explicit_width_tables(self):
        document = self.build('''.. csv-table::
   :width: 80%
   :widths: 20, 80
   :align: right

   FIXED_TABLE, long cell

.. csv-table::
   :widths: 20, 80

   AUTO_TABLE, long cell

.. note::

   NOTE_TABLE

.. code-block:: python
   :linenos:

   print("LINE_TABLE")
''')
        for marker in ('FIXED_TABLE', 'AUTO_TABLE', 'NOTE_TABLE', 'LINE_TABLE'):
            with self.subTest(marker=marker):
                table = document.xpath('//w:tbl[contains(string(.), $text)]', namespaces=NS, text=marker)[0]
                layout = table.xpath('string(w:tblPr/w:tblLayout/@w:type)', namespaces=NS)
                self.assertEqual(layout, 'fixed' if marker == 'FIXED_TABLE' else '')
                if marker == 'FIXED_TABLE':
                    widths = [int(value) for value in table.xpath('w:tblGrid/w:gridCol/@w:w', namespaces=NS)]
                    self.assertAlmostEqual(widths[1] / widths[0], 4, places=2)
                    self.assertEqual(table.xpath('string(w:tblPr/w:jc/@w:val)', namespaces=NS), 'right')

    def test_code_background_comes_from_template_and_keeps_highlighting(self):
        properties = self.style('Literal Block').find(W + 'pPr')
        properties.find(W + 'shd').set(W + 'fill', '00FF00')
        document = self.build('''.. code-block:: python
   :emphasize-lines: 1

   print("PLAIN_BACKGROUND")

.. code-block:: python
   :linenos:
   :emphasize-lines: 1

   print("LINENO_BACKGROUND")

.. parsed-literal::

   *PARSED_BACKGROUND*
''')
        for marker in ('PLAIN_BACKGROUND', 'LINENO_BACKGROUND', 'PARSED_BACKGROUND'):
            with self.subTest(marker=marker):
                paragraph = document.xpath('//w:p[contains(string(.), $text)]', namespaces=NS, text=marker)[0]
                self.assertEqual(paragraph.xpath('string(w:pPr/w:pStyle/@w:val)', namespaces=NS), 'LiteralBlock')
                self.assertFalse(paragraph.xpath('w:pPr/w:shd', namespaces=NS))
                if marker != 'PARSED_BACKGROUND':
                    self.assertTrue(paragraph.xpath('.//w:rPr/w:color', namespaces=NS))
                    self.assertTrue(paragraph.xpath('.//w:rPr/w:highlight', namespaces=NS))
                if marker == 'LINENO_BACKGROUND':
                    self.assertFalse(paragraph.xpath('ancestor::w:tbl[1]//w:pPr/w:shd', namespaces=NS))
        with zipfile.ZipFile(self.root / 'out' / 'Layout.docx') as output:
            styles = etree.fromstring(output.read('word/styles.xml'))
        self.assertEqual(styles.xpath('string(w:style[@w:styleId="LiteralBlock"]/w:pPr/w:shd/@w:fill)', namespaces=NS), '00FF00')
