import unittest
from unittest.mock import Mock

from docutils import nodes
from sphinx import addnodes
from sphinx.errors import ConfigError

from sphinxcontrib.docx.builder import DocxBuilder, insert_all_toctrees


class BuilderTests(unittest.TestCase):
    def test_invalid_table_caption_position_is_rejected(self):
        builder = Mock()
        builder.config.docx_table_caption_position = 'sideways'
        with self.assertRaisesRegex(ConfigError, 'docx_table_caption_position'):
            DocxBuilder.init(builder)

    def test_child_transform_failure_is_not_silently_ignored(self):
        tree = nodes.document('', '')
        tree += addnodes.toctree(includefiles=['broken'])
        env = Mock()
        env.get_doctree.side_effect = RuntimeError('broken child')
        with self.assertRaisesRegex(RuntimeError, 'broken child'):
            insert_all_toctrees(tree, 'index', env, [])

    def test_empty_output_filename_warns_and_is_skipped(self):
        builder = Mock()
        builder.config.docx_documents = [('index', '', {})]
        builder.env.all_docs = {'index'}
        builder._docx_documents = []
        DocxBuilder.prepare_writing(builder, [])
        self.assertEqual(builder._docx_documents, [])
        self.assertIn('invalid filename', builder._logger.warning.call_args_list[0][0][0])

    def test_write_accepts_sphinx_keyword_arguments(self):
        builder = Mock()
        builder.env.all_docs = {'index': 1}
        builder._docx_documents = []
        DocxBuilder.write(builder, build_docnames=None,
                          updated_docnames=['index'], method='all')
        builder.prepare_writing.assert_called_once_with({'index'})
