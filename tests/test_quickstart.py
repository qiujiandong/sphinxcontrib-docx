import contextlib
import io
from pathlib import Path
import runpy
import tempfile
import subprocess
import sys
import unittest
import zipfile

from sphinxcontrib.docx.quickstart import main


class QuickstartTests(unittest.TestCase):
    def test_generated_project_builds_with_unicode_configuration(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'preview project'
            with contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main([str(target), '--project', "中文 'Preview'",
                                       '--author', "O'Connor", '--language', 'zh_CN']), 0)
            source = target / 'source'
            config = runpy.run_path(str(source / 'conf.py'))
            self.assertEqual(config['project'], "中文 'Preview'")
            self.assertEqual(config['author'], "O'Connor")
            self.assertEqual(config['language'], 'zh_CN')
            self.assertIn('-m sphinx -b docx', output.getvalue())
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'docx', '-W',
                 str(source), str(target / 'build' / 'docx')],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with zipfile.ZipFile(target / 'build' / 'docx' / 'preview.docx') as doc:
                self.assertIsNone(doc.testzip())
                self.assertIn('Hello, DOCX!', doc.read('word/document.xml').decode())

    def test_nonempty_directory_is_not_modified(self):
        with tempfile.TemporaryDirectory() as directory:
            existing = Path(directory) / 'conf.py'
            existing.write_text('keep me', encoding='utf-8')
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error:
                    main([directory])
            self.assertNotEqual(error.exception.code, 0)
            self.assertEqual(existing.read_text(), 'keep me')
            self.assertEqual(list(Path(directory).iterdir()), [existing])

    def test_existing_empty_directory_uses_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            with contextlib.redirect_stdout(io.StringIO()):
                main([directory])
            config = runpy.run_path(str(Path(directory) / 'source' / 'conf.py'))
            self.assertEqual(config['language'], 'en')
            self.assertEqual(config['extensions'], ['sphinxcontrib.docx'])

    def test_file_target_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'file'
            target.write_text('keep me')
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    main([str(target)])
            self.assertEqual(target.read_text(), 'keep me')
