"""Regression tests for the TOC field structure in generated DOCX files."""
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

from lxml import etree
from sphinx.application import Sphinx

from create_style_file import create_style_file

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}


def _build(source_dir, out_dir, conf_extra='', index_extra=''):
    source = Path(source_dir)
    out = Path(out_dir)
    (source / 'conf.py').write_text(
        "extensions = ['sphinxcontrib.docx']\nproject = 'TOCTest'\n"
        + conf_extra + '\n'
    )
    (source / 'index.rst').write_text(
        'Root title\n==========\n\nRoot content.\n\n' + index_extra
    )
    (source / 'child.rst').write_text(
        'Child title\n===========\n\nChild content.\n'
    )
    app = Sphinx(str(source), str(source), str(out),
                 str(out / '_cache'), 'docx', status=None)
    app.build()
    return out


def _read_xml(docx_path, member):
    with zipfile.ZipFile(docx_path) as zf:
        return etree.fromstring(zf.read(member))


class TocFieldStructureTests(unittest.TestCase):

    def setUp(self):
        create_style_file()

    def test_toc_field_contains_toc_instruction(self):
        """instrText must contain a TOC field instruction with a \b bookmark."""
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / 'source'
            source.mkdir()
            out = Path(d) / 'out'
            out.mkdir()
            index_toctree = '.. toctree::\n\n   child\n'
            _build(source, out, index_extra=index_toctree)

            xml = _read_xml(out / 'TOCTest.docx', 'word/document.xml')
            instr_texts = xml.xpath('//w:instrText/text()', namespaces=NS)
            toc_instrs = [t for t in instr_texts if 'TOC' in t]
            self.assertTrue(toc_instrs, 'No TOC instrText found in document.xml')
            instr = toc_instrs[0]
            self.assertIn(r'\b "', instr, r'TOC field missing \b bookmark arg')
            self.assertIn(r'\h', instr, r'TOC field missing \h hyperlink switch')

    def test_toc_field_begin_separate_end_sequence(self):
        """The TOC field must have begin → separate → end fldChar sequence."""
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / 'source'
            source.mkdir()
            out = Path(d) / 'out'
            out.mkdir()
            _build(source, out, index_extra='.. toctree::\n\n   child\n')

            xml = _read_xml(out / 'TOCTest.docx', 'word/document.xml')
            # Collect all fldChar types in document order
            char_types = xml.xpath(
                '//w:fldChar/@w:fldCharType', namespaces=NS)
            # At minimum we need begin, separate, end for the TOC
            self.assertIn('begin', char_types)
            self.assertIn('separate', char_types)
            self.assertIn('end', char_types)
            begin_idx = char_types.index('begin')
            sep_idx = char_types.index('separate')
            end_idx = char_types.index('end')
            self.assertLess(begin_idx, sep_idx)
            self.assertLess(sep_idx, end_idx)

    def test_toc_contains_child_title_hyperlink(self):
        """Child document title must appear as a hyperlink in the TOC."""
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / 'source'
            source.mkdir()
            out = Path(d) / 'out'
            out.mkdir()
            _build(source, out, index_extra='.. toctree::\n\n   child\n')

            xml = _read_xml(out / 'TOCTest.docx', 'word/document.xml')
            hyperlinks = xml.xpath('//w:hyperlink', namespaces=NS)
            hyperlink_texts = [
                ''.join(h.itertext()) for h in hyperlinks]
            matches = [t for t in hyperlink_texts if 'Child title' in t]
            self.assertTrue(matches,
                            'Child title not found in any TOC hyperlink')

    def test_toc_bookmark_name_matches_field(self):
        """The \\b bookmark name in the field must exist in bookmarkStart."""
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / 'source'
            source.mkdir()
            out = Path(d) / 'out'
            out.mkdir()
            _build(source, out, index_extra='.. toctree::\n\n   child\n')

            xml = _read_xml(out / 'TOCTest.docx', 'word/document.xml')
            instr_texts = xml.xpath('//w:instrText/text()', namespaces=NS)
            toc_instr = next((t for t in instr_texts if 'TOC' in t), None)
            self.assertIsNotNone(toc_instr)
            m = re.search(r'\\b "([^"]+)"', toc_instr)
            self.assertIsNotNone(m, r'Could not parse \b "name" from instrText')
            bookmark_name = m.group(1)
            existing = set(xml.xpath(
                '//w:bookmarkStart/@w:name', namespaces=NS))
            self.assertIn(bookmark_name, existing,
                          f'Bookmark "{bookmark_name}" not found in document')

    def test_toc_maxdepth_limits_heading_levels(self):
        """maxdepth: 2 should produce \\o "1-N" range (N = section_level + maxdepth)."""
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / 'source'
            source.mkdir()
            out = Path(d) / 'out'
            out.mkdir()
            _build(source, out,
                   index_extra='.. toctree::\n   :maxdepth: 2\n\n   child\n')

            xml = _read_xml(out / 'TOCTest.docx', 'word/document.xml')
            instr_texts = xml.xpath('//w:instrText/text()', namespaces=NS)
            toc_instr = next((t for t in instr_texts if 'TOC' in t), None)
            self.assertIsNotNone(toc_instr)
            self.assertRegex(
                toc_instr, r'\\o "1-\d+"',
                'maxdepth: 2 should produce a \\o "1-N" range in instrText')

    def test_toc_no_maxdepth_omits_level_range(self):
        """Without maxdepth the field must not contain \\o "1-N"."""
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / 'source'
            source.mkdir()
            out = Path(d) / 'out'
            out.mkdir()
            _build(source, out, index_extra='.. toctree::\n\n   child\n')

            xml = _read_xml(out / 'TOCTest.docx', 'word/document.xml')
            instr_texts = xml.xpath('//w:instrText/text()', namespaces=NS)
            toc_instr = next((t for t in instr_texts if 'TOC' in t), None)
            self.assertIsNotNone(toc_instr)
            self.assertNotRegex(
                toc_instr, r'\\o "1-\d+"',
                'No maxdepth should not produce \\o "1-N" level range')


class TocUpdateFieldsTests(unittest.TestCase):

    def setUp(self):
        create_style_file()

    def test_update_fields_true_sets_flag_in_settings(self):
        """docx_update_fields = True must set w:updateFields/@w:val to 'true'."""
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / 'source'
            source.mkdir()
            out = Path(d) / 'out'
            out.mkdir()
            _build(source, out,
                   conf_extra='docx_update_fields = True',
                   index_extra='.. toctree::\n\n   child\n')

            xml = _read_xml(out / 'TOCTest.docx', 'word/settings.xml')
            vals = xml.xpath(
                '//w:updateFields/@w:val', namespaces=NS)
            self.assertTrue(
                vals and vals[-1] == 'true',
                'w:updateFields/@w:val should be "true" when docx_update_fields=True')

    def test_update_fields_default_does_not_force_update(self):
        """Default (docx_update_fields = False) must not set updateFields to true."""
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / 'source'
            source.mkdir()
            out = Path(d) / 'out'
            out.mkdir()
            _build(source, out,
                   index_extra='.. toctree::\n\n   child\n')

            xml = _read_xml(out / 'TOCTest.docx', 'word/settings.xml')
            vals = xml.xpath(
                '//w:updateFields/@w:val', namespaces=NS)
            self.assertFalse(
                vals and vals[-1] == 'true',
                'w:updateFields must not be "true" when docx_update_fields is default')


if __name__ == '__main__':
    unittest.main()
