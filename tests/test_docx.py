import datetime
import unittest
from pathlib import Path
import tempfile
import zipfile

from docxbuilder.docx.docx import DocxDocument, convert_to_W3CDTF_string


class DocxTests(unittest.TestCase):
    def test_timezone_without_offset_is_treated_as_local(self):
        class LocalTimezone(datetime.tzinfo):
            def utcoffset(self, value):
                return None

            def dst(self, value):
                return None
        value = datetime.datetime(2020, 1, 1)
        self.assertEqual(convert_to_W3CDTF_string(value.replace(tzinfo=LocalTimezone())),
                         convert_to_W3CDTF_string(value))

    def test_missing_document_relationship_has_clear_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'invalid.docx'
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr('_rels/.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>')
            with self.assertRaisesRegex(ValueError, 'document relationship'):
                DocxDocument(path)

    def test_missing_styles_part_has_clear_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'invalid.docx'
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr('_rels/.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
                archive.writestr('word/document.xml', '<document/>')
                archive.writestr('word/_rels/document.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>')
            with self.assertRaisesRegex(ValueError, 'styles part'):
                DocxDocument(path)
