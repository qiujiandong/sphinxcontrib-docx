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
