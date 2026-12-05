import datetime
import unittest
from pathlib import Path
import tempfile
import zipfile

from sphinxcontrib.docx.docx.docx import DocxDocument, convert_to_W3CDTF_string


class DocxTests(unittest.TestCase):
    def test_style_indent_inherits_without_losing_explicit_zero(self):
        from lxml import etree
        document = DocxDocument.__new__(DocxDocument)
        document.styles = etree.fromstring(b'''<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
          <w:style w:styleId="Base"><w:pPr><w:ind w:left="360"/></w:pPr></w:style>
          <w:style w:styleId="Child"><w:basedOn w:val="Base"/><w:pPr><w:ind w:right="100"/></w:pPr></w:style>
          <w:style w:styleId="Zero"><w:basedOn w:val="Base"/><w:pPr><w:ind w:left="0"/></w:pPr></w:style>
          <w:style w:styleId="Start"><w:pPr><w:ind w:start="240"/></w:pPr></w:style>
          <w:style w:styleId="CycleA"><w:basedOn w:val="CycleB"/></w:style>
          <w:style w:styleId="CycleB"><w:basedOn w:val="CycleA"/></w:style>
        </w:styles>''')
        for style, expected in [('Child', '360'), ('Zero', '0'), ('Start', '240'),
                                ('CycleA', None), ('Missing', None), (None, None)]:
            with self.subTest(style=style):
                self.assertEqual(document.get_indent(style), expected)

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

    def test_templates_without_optional_relationships_can_be_composed(self):
        import io
        from lxml import etree
        from create_style_file import create_style_file
        from sphinxcontrib.docx.docx import docx

        create_style_file()
        for excluded in [docx.REL_TYPE_FOOTNOTES, docx.REL_TYPE_NUMBERING]:
            with self.subTest(excluded=excluded):
                template = io.BytesIO()
                with zipfile.ZipFile('sphinxcontrib/docx/docx/style.docx') as source:
                    with zipfile.ZipFile(template, 'w') as target:
                        for name in source.namelist():
                            data = source.read(name)
                            if name == 'word/_rels/document.xml.rels':
                                relationships = etree.fromstring(data)
                                for rel in list(relationships):
                                    if rel.get('Type') == excluded:
                                        relationships.remove(rel)
                                data = etree.tostring(relationships)
                            target.writestr(name, data)
                template.seek(0)
                composer = docx.DocxComposer(template, False)
                props, _ = docx.classify_properties({})
                with zipfile.ZipFile(io.BytesIO(composer.asbytes(False, props))) as result:
                    self.assertIsNone(result.testzip())
                    self.assertIn('word/document.xml', result.namelist())

    def test_collect_numbering_from_header_and_footer(self):
        import io
        from sphinxcontrib.docx.docx import docx

        contents = io.BytesIO()
        with zipfile.ZipFile(contents, 'w') as archive:
            for name, number in [('header1.xml', 98), ('footer1.xml', 99)]:
                archive.writestr('word/' + name,
                                 '<w:p xmlns:w="%s"><w:pPr><w:numPr>'
                                 '<w:numId w:val="%s"/></w:numPr></w:pPr></w:p>'
                                 % (docx.NSPREFIXES['w'], number))
        contents.seek(0)
        document = DocxDocument.__new__(DocxDocument)
        document.docpath = 'word/document.xml'
        with zipfile.ZipFile(contents) as document.docx:
            self.assertEqual(document.collect_num_ids([
                {'Target': 'header1.xml'}, {'Target': 'footer1.xml'},
                {'Target': 'https://example.com', 'TargetMode': 'External'},
            ]), {98, 99})

    def test_table_margin_inheritance_preserves_explicit_zero(self):
        from sphinxcontrib.docx.docx import docx

        for side in ['left', 'right']:
            with self.subTest(side=side):
                style = docx.make_element_tree([
                    ['w:style', {'w:styleId': 'ZeroMargin', 'w:type': 'table'}],
                    [['w:tblPr'], [['w:tblCellMar'],
                        [['w:' + side, {'w:w': '0', 'w:type': 'dxa'}]]]],
                ])
                composer = docx.DocxComposer.__new__(docx.DocxComposer)
                composer._style_info = {'ZeroMargin': docx.StyleInfo(style)}
                composer._table_margin_cache = {}
                expected = (0, 115) if side == 'left' else (115, 0)
                self.assertEqual(composer.get_table_horizon_margin('ZeroMargin'), expected)
                self.assertEqual(composer.get_table_horizon_margin('ZeroMargin'), expected)

    def test_invalid_property_names_are_reported_without_losing_valid_properties(self):
        from sphinxcontrib.docx.docx.docx import classify_properties

        for key in ['', None, 123, ('tuple',)]:
            with self.subTest(key=key):
                properties, invalids = classify_properties({key: 'invalid', 'title': 'Kept'})
                self.assertIn(key, invalids)
                self.assertEqual(properties['core'], {'title': 'Kept'})
                self.assertEqual(properties['custom'], {})

    def test_invalid_last_printed_values_are_reported(self):
        from sphinxcontrib.docx.docx.docx import classify_properties

        for value in [123, None, True, [], {}, 'not a date']:
            with self.subTest(value=value):
                properties, invalids = classify_properties({'lastPrinted': value})
                self.assertIn('lastPrinted', invalids)
                self.assertNotIn('lastPrinted', properties['core'])

    def test_last_printed_accepts_dates_datetimes_and_strings(self):
        from sphinxcontrib.docx.docx.docx import classify_properties

        for value, expected in [
                (datetime.date(2020, 1, 2), '2020-01-02T00:00:00'),
                (datetime.datetime(2020, 1, 2, 3, 4, 5), '2020-01-02T03:04:05'),
                ('2020-01-02T03:04:05', '2020-01-02T03:04:05')]:
            with self.subTest(value=value):
                properties, invalids = classify_properties({'lastPrinted': value})
                self.assertEqual(invalids, {})
                self.assertEqual(properties['core']['lastPrinted'], expected)

    def test_relationship_collection_handles_cycles_and_shared_targets(self):
        import io
        from lxml import etree
        from sphinxcontrib.docx.docx import docx

        contents = io.BytesIO()
        with zipfile.ZipFile(contents, 'w') as archive:
            for name in ['a', 'b', 'shared']:
                archive.writestr('word/' + name + '.xml', '<root/>')
            for name, targets in [('a', ['b.xml', 'shared.xml', 'a.xml']),
                                  ('b', ['a.xml', 'shared.xml'])]:
                relationships = docx.make_relationships([
                    {'Id': 'rId%d' % index, 'Type': 'urn:test', 'Target': target}
                    for index, target in enumerate(targets, 1)])
                archive.writestr('word/_rels/' + name + '.xml.rels',
                                 etree.tostring(relationships))
        contents.seek(0)
        document = DocxDocument.__new__(DocxDocument)
        document.docpath = 'word/document.xml'
        with zipfile.ZipFile(contents) as document.docx:
            files = document.collect_all_relation_files([
                {'Target': 'a.xml'}, {'Target': './a.xml'},
                {'Target': 'https://example.com', 'TargetMode': 'External'},
            ])
        self.assertEqual(files, {
            'word/a.xml', 'word/b.xml', 'word/shared.xml',
            'word/_rels/a.xml.rels', 'word/_rels/b.xml.rels',
        })

    def test_footnote_separators_use_valid_types_without_duplicates(self):
        from sphinxcontrib.docx.docx import docx

        separators = docx.make_element_tree([
            ['w:footnotes'],
            [['w:footnote', {'w:type': 'separator', 'w:id': '-1'}],
             [['w:p'], [['w:r'], [['w:separator']]]]],
            [['w:footnote', {'w:type': 'continuationSeparator', 'w:id': '0'}],
             [['w:p'], [['w:r'], [['w:continuationSeparator']]]]],
        ])
        for original in [None, separators]:
            with self.subTest(has_separators=original is not None):
                notes, _, _ = docx.collect_referenced_footnotes(
                    original, docx.make_element_tree([['w:document']]))
                self.assertEqual(len(notes), 2)
                self.assertEqual({note.get(docx.norm_name('w:type')) for note in notes.values()},
                                 {'separator', 'continuationSeparator'})
                for note in notes.values():
                    kind = note.get(docx.norm_name('w:type'))
                    self.assertEqual(len(docx.get_elements(note, './/w:' + kind)), 1)

    def test_cover_data_is_reused_with_both_custom_xml_namespaces(self):
        import io
        from lxml import etree
        from create_style_file import create_style_file
        from sphinxcontrib.docx.docx import docx

        create_style_file()
        old_relation = docx.REL_TYPE_CUSTOM_XML_PROPS
        new_relation = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/customXmlProps'
        old_namespace = docx.NSPREFIXES['ds']
        new_namespace = 'http://schemas.openxmlformats.org/officeDocument/2006/customXml'
        for relation in [old_relation, new_relation]:
            for namespace in [old_namespace, new_namespace]:
                with self.subTest(relation=relation, namespace=namespace):
                    template = io.BytesIO()
                    with zipfile.ZipFile('sphinxcontrib/docx/docx/style.docx') as source:
                        with zipfile.ZipFile(template, 'w') as target:
                            for name in source.namelist():
                                data = source.read(name)
                                if name == 'customXml/_rels/item1.xml.rels':
                                    data = data.replace(old_relation.encode(), relation.encode())
                                elif name == 'customXml/itemProps1.xml':
                                    data = data.replace(old_namespace.encode(), namespace.encode())
                                target.writestr(name, data)
                    template.seek(0)
                    composer = docx.DocxComposer(template, True)
                    self.assertEqual(composer.style_docx.get_custom_xml_path(
                        docx.COVER_PAGE_PROPERTY_ITEMID), 'customXml/item1.xml')
                    self.assertIsNone(composer.style_docx.get_custom_xml_path('{unknown}'))
                    props, _ = docx.classify_properties({'companyAddress': 'Updated address'})
                    with zipfile.ZipFile(io.BytesIO(composer.asbytes(False, props))) as result:
                        self.assertNotIn('customXml/item2.xml', result.namelist())
                        self.assertEqual([name for name in result.namelist()
                                          if name.startswith('customXml/itemProps')],
                                         ['customXml/itemProps1.xml'])
                        cover = etree.fromstring(result.read('customXml/item1.xml'))
                        address = cover.find(
                            '{http://schemas.microsoft.com/office/2006/coverPageProps}CompanyAddress')
                        self.assertIsNotNone(address)
                        self.assertEqual(address.text, 'Updated address')
