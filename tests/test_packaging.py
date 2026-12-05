import builtins
import runpy
import unittest
from unittest.mock import patch

from setuptools.command.build_py import build_py


class PackagingTests(unittest.TestCase):
    def test_setup_does_not_require_new_setuptools_build_module(self):
        original_import = builtins.__import__

        def import_without_build(name, *args, **kwargs):
            if name == 'setuptools.command.build':
                raise ImportError('setuptools older than 62.4')
            return original_import(name, *args, **kwargs)

        with patch('setuptools.setup') as setup:
            with patch('builtins.__import__', side_effect=import_without_build):
                runpy.run_path('setup.py')
        command = setup.call_args.kwargs['cmdclass']['build_py']
        self.assertTrue(issubclass(command, build_py))

    def test_fork_distribution_metadata(self):
        with patch('setuptools.setup') as setup:
            runpy.run_path('setup.py')
        metadata = setup.call_args.kwargs
        self.assertEqual(metadata['name'], 'sphinxcontrib-docx')
        self.assertEqual(metadata['version'], '0.2.0.dev0')
        self.assertIn('sphinx-docx-quickstart=sphinxcontrib.docx.quickstart:main',
                      metadata['entry_points']['console_scripts'])
        self.assertEqual(metadata['url'], 'https://github.com/qiujiandong/sphinxcontrib-docx')
        self.assertEqual(metadata['author'], 'amedama41')
        self.assertEqual(set(metadata['packages']),
                         {'sphinxcontrib.docx', 'sphinxcontrib.docx.docx'})
        self.assertEqual(metadata['package_data'],
                         {'sphinxcontrib.docx.docx': ['style.docx']})
        self.assertEqual(metadata['long_description_content_type'], 'text/markdown')

    def test_runtime_requirements_match_the_tested_baseline(self):
        from packaging.specifiers import SpecifierSet
        from packaging.requirements import Requirement

        with patch('setuptools.setup') as setup:
            runpy.run_path('setup.py')
        metadata = setup.call_args.kwargs
        python = SpecifierSet(metadata['python_requires'])
        self.assertNotIn('3.9', python)
        self.assertNotIn('3.10', python)
        self.assertIn('3.11', python)
        sphinx = next(Requirement(value) for value in metadata['install_requires']
                      if Requirement(value).name == 'Sphinx')
        self.assertNotIn('4.1.2', sphinx.specifier)
        for version in ('4.2.0', '7.4.7', '8.2.3', '9.2.0'):
            self.assertIn(version, sphinx.specifier)
        self.assertNotIn('Programming Language :: Python :: 2.7', metadata['classifiers'])
