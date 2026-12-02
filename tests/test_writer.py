import unittest

from docxbuilder import docx
from docxbuilder.writer import SdtElement, Table


class WriterTests(unittest.TestCase):
    def test_table_cell_accepts_content_without_keep_next(self):
        class ContentControl(SdtElement):
            def to_xml(self):
                return docx.make_element_tree([['w:sdt']])
        table = Table(None, (100, 1.0), [1.0], 0, 'left',
                      0, False, False, None, False)
        cell = [ContentControl()]
        result = table.make_cell(0, None, cell, [(None, cell)], True, False)
        self.assertTrue(docx.get_elements(result, 'w:sdt'))
