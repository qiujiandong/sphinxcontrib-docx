# -*- coding: utf-8 -*-
import os
from setuptools.command.build_py import build_py
from setuptools import setup

class CustomBuild(build_py):
    def run(self):
        from create_style_file import create_style_file
        create_style_file()
        return super(CustomBuild, self).run()

BASEDIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASEDIR, 'README.rst'), 'r') as f:
    LONG_DESCRIPTION = f.read()

setup(
    name='sphinxcontrib-docx',
    version='0.1.0',
    description='Sphinx docx builder extension',
    long_description=LONG_DESCRIPTION,
    long_description_content_type='text/x-rst',
    url='https://github.com/qiujiandong/sphinxcontrib-docx',
    project_urls={
        'Source': 'https://github.com/qiujiandong/sphinxcontrib-docx',
        'Issues': 'https://github.com/qiujiandong/sphinxcontrib-docx/issues',
        'Documentation': 'https://github.com/qiujiandong/sphinxcontrib-docx#readme',
    },
    maintainer='Jiandong Qiu',
    author='amedama41',
    author_email='kamo.devel41@gmail.com',
    keywords=['sphinx', 'extension', 'docx', 'OpenXML'],
    packages=[
        'docxbuilder',
        'docxbuilder.docx',
    ],
    install_requires=[
        "Sphinx>=1.7.6",
        "lxml",
        "pillow",
        "six",
    ],
    extras_require={
        'math': ['latex2mathml', 'mathml2omml'],
    },
    python_requires='>=2.7,!=3.0.*,!=3.1.*,!=3.2.*,!=3.3.*,!=3.4.*',
    package_data={
        'docxbuilder.docx': ['style.docx'],
    },
    classifiers=[
        'Framework :: Sphinx :: Extension',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 2.7',
        'Programming Language :: Python :: 3',
        'Topic :: Documentation :: Sphinx',
    ],
    cmdclass={
        'build_py': CustomBuild,
    }
)
