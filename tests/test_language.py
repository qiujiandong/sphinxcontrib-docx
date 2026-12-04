import io
import unittest
import zipfile

from lxml import etree

from create_style_file import create_style_file
from sphinxcontrib.docx.docx import docx


class LanguageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        create_style_file()

    def test_language_updates_default_text_and_theme_slots(self):
        for language in ['zh_CN', 'zh-TW', 'ja', 'ko', 'en_US', 'ar', 'he']:
            with self.subTest(language=language):
                composer = docx.DocxComposer('sphinxcontrib/docx/docx/style.docx', False)
                original_lang = docx.get_elements(
                    composer.style_docx.styles, 'w:docDefaults/w:rPrDefault/w:rPr/w:lang')[0]
                original_theme = docx.get_elements(
                    composer.style_docx.settings, 'w:themeFontLang')[0]
                originals = [dict(original_lang.attrib), dict(original_theme.attrib)]
                props, _ = docx.classify_properties({'language': language})
                with zipfile.ZipFile(io.BytesIO(composer.asbytes(False, props))) as output:
                    styles = etree.fromstring(output.read('word/styles.xml'))
                    settings = etree.fromstring(output.read('word/settings.xml'))
                elements = [docx.get_elements(styles, 'w:docDefaults/w:rPrDefault/w:rPr/w:lang')[0],
                            docx.get_elements(settings, 'w:themeFontLang')[0]]
                normalized = language.replace('_', '-')
                base = normalized.split('-')[0]
                for element, original in zip(elements, originals):
                    self.assertEqual(element.get(docx.norm_name('w:val')), normalized)
                    self.assertEqual(element.get(docx.norm_name('w:eastAsia')),
                                     normalized if base in ('zh', 'ja', 'ko')
                                     else original.get(docx.norm_name('w:eastAsia')))
                    self.assertEqual(element.get(docx.norm_name('w:bidi')),
                                     normalized if base in ('ar', 'fa', 'he', 'ur')
                                     else original.get(docx.norm_name('w:bidi')))

    def test_missing_language_elements_are_created(self):
        composer = docx.DocxComposer('sphinxcontrib/docx/docx/style.docx', False)
        styles = composer.style_docx.styles
        for defaults in docx.get_elements(styles, 'w:docDefaults'):
            styles.remove(defaults)
        for rel in list(composer.style_docx.relationships):
            if rel.get('Type') == docx.REL_TYPE_SETTINGS:
                composer.style_docx.relationships.remove(rel)
        props, _ = docx.classify_properties({'language': 'zh_CN'})
        with zipfile.ZipFile(io.BytesIO(composer.asbytes(True, props))) as output:
            styles = etree.fromstring(output.read('word/styles.xml'))
            settings = etree.fromstring(output.read('word/settings.xml'))
        self.assertEqual(docx.get_elements(styles, 'w:docDefaults/w:rPrDefault/w:rPr/w:lang')[0]
                         .get(docx.norm_name('w:eastAsia')), 'zh-CN')
        self.assertEqual(docx.get_elements(settings, 'w:themeFontLang')[0]
                         .get(docx.norm_name('w:eastAsia')), 'zh-CN')
        self.assertTrue(docx.get_elements(settings, 'w:updateFields'))

    def test_absent_language_preserves_template_settings(self):
        composer = docx.DocxComposer('sphinxcontrib/docx/docx/style.docx', False)
        original_styles = etree.tostring(composer.style_docx.styles)
        original_settings = etree.tostring(composer.style_docx.settings)
        props, _ = docx.classify_properties({})
        with zipfile.ZipFile(io.BytesIO(composer.asbytes(False, props))) as output:
            self.assertEqual(etree.tostring(etree.fromstring(output.read('word/styles.xml'))),
                             original_styles)
            self.assertEqual(etree.tostring(etree.fromstring(output.read('word/settings.xml'))),
                             original_settings)

    def test_default_styles_follow_the_theme_for_east_asian_fonts(self):
        composer = docx.DocxComposer('sphinxcontrib/docx/docx/style.docx', False)
        styles = composer.style_docx.styles
        for style_id, theme in [
                ('Title', 'majorEastAsia'), ('TitleChar', 'majorEastAsia'),
                ('Subtitle', 'majorEastAsia'), ('SubtitleChar', 'majorEastAsia'),
                ('Literal', 'minorEastAsia'), ('LiteralBlock', 'minorEastAsia'),
                ('DescName', 'minorEastAsia'), ('OptionList', 'minorEastAsia'),
                ('BalloonText', 'minorEastAsia'), ('BalloonTextChar', 'minorEastAsia')]:
            with self.subTest(style_id=style_id):
                fonts = docx.get_elements(
                    styles, 'w:style[@w:styleId="%s"]//w:rFonts' % style_id)[0]
                self.assertIsNone(fonts.get(docx.norm_name('w:eastAsia')))
                self.assertEqual(fonts.get(docx.norm_name('w:eastAsiaTheme')), theme)
        for style_id in ['Literal', 'LiteralBlock', 'DescName', 'OptionList']:
            fonts = docx.get_elements(
                styles, 'w:style[@w:styleId="%s"]//w:rFonts' % style_id)[0]
            self.assertEqual(fonts.get(docx.norm_name('w:ascii')), 'Consolas')
            self.assertEqual(fonts.get(docx.norm_name('w:hAnsi')), 'Consolas')
            self.assertIsNone(fonts.get(docx.norm_name('w:hAnsiTheme')))

    def test_default_cover_controls_have_neutral_names(self):
        with zipfile.ZipFile('sphinxcontrib/docx/docx/style.docx') as template:
            document = etree.fromstring(template.read('word/document.xml'))
        aliases = docx.get_elements(document, './/w:alias')
        names = [element.get(docx.norm_name('w:val')) for element in aliases]
        self.assertIn('Title', names)
        self.assertIn('Subtitle', names)

    def test_generated_theme_contains_language_specific_font_profiles(self):
        a = {'a': docx.NSPREFIXES['a']}
        for language, script, heading, body in [
                ('zh_CN', 'Hans', '黑体', '宋体'),
                ('zh_TW', 'Hant', '新細明體', '新細明體'),
                ('ja', 'Jpan', '游ゴシック Medium', '游ゴシック Medium'),
                ('ko', 'Hang', '맑은 고딕', '맑은 고딕')]:
            with self.subTest(language=language):
                composer = docx.DocxComposer('sphinxcontrib/docx/docx/style.docx', False)
                props, _ = docx.classify_properties({'language': language})
                with zipfile.ZipFile(io.BytesIO(composer.asbytes(False, props))) as output:
                    theme = etree.fromstring(output.read('word/theme/theme1.xml'))
                    settings = etree.fromstring(output.read('word/settings.xml'))
                self.assertEqual(theme.xpath(
                    'string(a:themeElements/a:fontScheme/a:majorFont/a:font[@script="%s"]/@typeface)'
                    % script, namespaces=a), heading)
                self.assertEqual(theme.xpath(
                    'string(a:themeElements/a:fontScheme/a:minorFont/a:font[@script="%s"]/@typeface)'
                    % script, namespaces=a), body)
                self.assertEqual(docx.get_elements(settings, 'w:themeFontLang')[0]
                                 .get(docx.norm_name('w:eastAsia')), language.replace('_', '-'))
                self.assertEqual(theme.xpath(
                    'string(a:themeElements/a:fontScheme/a:majorFont/a:latin/@typeface)',
                    namespaces=a), 'Arial')
                self.assertEqual(theme.xpath(
                    'string(a:themeElements/a:fontScheme/a:minorFont/a:latin/@typeface)',
                    namespaces=a), 'Times New Roman')

    def test_explicit_custom_template_font_is_preserved(self):
        composer = docx.DocxComposer('sphinxcontrib/docx/docx/style.docx', False)
        fonts = docx.get_elements(
            composer.style_docx.styles, 'w:style[@w:styleId="Title"]/w:rPr/w:rFonts')[0]
        fonts.set(docx.norm_name('w:eastAsia'), 'Custom Font')
        fonts.attrib.pop(docx.norm_name('w:eastAsiaTheme'), None)
        props, _ = docx.classify_properties({'language': 'zh_CN'})
        with zipfile.ZipFile(io.BytesIO(composer.asbytes(False, props))) as output:
            styles = etree.fromstring(output.read('word/styles.xml'))
        result = docx.get_elements(styles, 'w:style[@w:styleId="Title"]/w:rPr/w:rFonts')[0]
        self.assertEqual(result.get(docx.norm_name('w:eastAsia')), 'Custom Font')
        self.assertIsNone(result.get(docx.norm_name('w:eastAsiaTheme')))
