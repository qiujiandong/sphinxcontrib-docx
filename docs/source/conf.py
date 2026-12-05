import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

project = 'sphinxcontrib-docx Documentation'
copyright = '2019, amedama41; 2026, Jiandong Qiu'
author = 'amedama41'
release = '0.2.0.dev0'
extensions = [
    'sphinxcontrib.docx',
    'sphinx.ext.autodoc',
    'sphinx.ext.graphviz',
    'sphinx.ext.mathjax',
]

autodoc_member_order = 'bysource'
math_number_all = True
numfig = True
numfig_secnum_depth = 2

docx_documents = [
    ('index', 'sphinxcontrib-docx.docx', {
        'title': project,
        'creator': author,
        'subject': 'Documentation for the sphinxcontrib-docx extension',
        'created': '2019-08-04',
        'keywords': ['Sphinx', 'sphinxcontrib-docx', 'Office Word'],
        'publishDate': datetime.date.today(),
        'version': release,
    }, True),
]
docx_pagebreak_before_file = 1
docx_table_options = {'row_splittable': False}

language = 'en'
pygments_style = 'monokai'
html_theme = 'sphinx_rtd_theme'
