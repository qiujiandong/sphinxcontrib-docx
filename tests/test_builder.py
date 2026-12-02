import unittest
from unittest.mock import Mock

from docutils import nodes
from sphinx import addnodes

from docxbuilder.builder import DocxBuilder, insert_all_toctrees


class BuilderTests(unittest.TestCase):
    def test_child_transform_failure_is_not_silently_ignored(self):
        tree = nodes.document('', '')
        tree += addnodes.toctree(includefiles=['broken'])
        env = Mock()
        env.get_doctree.side_effect = RuntimeError('broken child')
        with self.assertRaisesRegex(RuntimeError, 'broken child'):
            insert_all_toctrees(tree, 'index', env, [])
