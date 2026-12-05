# -*- coding: utf-8 -*-
import os
import runpy
from setuptools.command.build_py import build_py
from setuptools import setup

class CustomBuild(build_py):
    def run(self):
        runpy.run_path(os.path.join(BASEDIR, 'create_style_file.py'), run_name='__main__')
        return super(CustomBuild, self).run()

BASEDIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASEDIR, 'README.md'), 'r', encoding='utf-8') as f:
    LONG_DESCRIPTION = f.read()

setup(
    name='sphinxcontrib-docx',
    version='0.1.0',
    description='Sphinx docx builder extension',
    long_description=LONG_DESCRIPTION,
    long_description_content_type='text/markdown',
    license='MIT',
    license_files=['LICENSE', 'sphinxcontrib/docx/docx/LICENSE.python-docx'],
    url='https://github.com/qiujiandong/sphinxcontrib-docx',
    project_urls={
        'Source': 'https://github.com/qiujiandong/sphinxcontrib-docx',
        'Issues': 'https://github.com/qiujiandong/sphinxcontrib-docx/issues',
        'Documentation': 'https://github.com/qiujiandong/sphinxcontrib-docx#readme',
    },
    maintainer='Jiandong Qiu',
    maintainer_email='qiujiandong1998@gmail.com',
    author='amedama41',
    author_email='kamo.devel41@gmail.com',
    keywords=['sphinx', 'extension', 'docx', 'OpenXML'],
    packages=[
        'sphinxcontrib.docx',
        'sphinxcontrib.docx.docx',
    ],
    entry_points={
        'console_scripts': [
            'sphinx-docx-quickstart=sphinxcontrib.docx.quickstart:main',
        ],
    },
    install_requires=[
        "Sphinx>=4.2.0",
        "lxml",
        "pillow",
    ],
    extras_require={
        'math': ['latex2mathml', 'mathml2omml'],
    },
    python_requires='>=3.11',
    package_data={
        'sphinxcontrib.docx.docx': ['style.docx'],
    },
    classifiers=[
        'Framework :: Sphinx :: Extension',
        'Programming Language :: Python :: 3 :: Only',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: Python :: 3.13',
        'Programming Language :: Python :: 3',
        'Topic :: Documentation :: Sphinx',
    ],
    cmdclass={
        'build_py': CustomBuild,
    }
)
