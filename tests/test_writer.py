import unittest

from sphinxcontrib.docx import docx
from sphinxcontrib.docx.writer import SdtElement, Table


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

    def test_em_matches_the_assumed_twelve_point_font(self):
        from sphinxcontrib.docx.writer import convert_to_twip_size

        self.assertEqual(convert_to_twip_size('1em', 1000),
                         convert_to_twip_size('12pt', 1000))
        self.assertEqual(convert_to_twip_size('2.5em', 1000),
                         convert_to_twip_size('30pt', 1000))
