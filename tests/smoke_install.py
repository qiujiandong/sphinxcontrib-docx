"""Run with an installed wheel using `python -I tests/smoke_install.py`."""
from importlib import resources, util
from importlib.metadata import version
from pathlib import Path
import tempfile
import subprocess
import sys
import zipfile

from lxml import etree
from PIL import Image
from sphinx.application import Sphinx


assert util.find_spec('docxbuilder') is None
assert (resources.files('sphinxcontrib.docx.docx') / 'style.docx').is_file()
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    source = root / 'source'
    source.mkdir()
    (source / 'conf.py').write_text(
        "extensions = ['sphinxcontrib.docx']\nproject = 'Installed'\nlanguage = 'zh_CN'\n",
        encoding='utf-8')
    (source / 'index.rst').write_text(
        'Installed package\n=================\n\nWheel smoke test.\n\n'
        '.. image:: sample.png\n\n'
        '.. code-block:: python\n\n   print("hello")\n\n'
        '.. math::\n\n   x^2 + y^2 = z^2\n', encoding='utf-8')
    Image.new('RGB', (16, 16), 'white').save(source / 'sample.png')
    app = Sphinx(str(source), str(source), str(root / 'out'),
                 str(root / 'cache'), 'docx', status=None, warningiserror=True)
    app.build()
    assert app.statuscode == 0
    with zipfile.ZipFile(root / 'out' / 'Installed.docx') as document:
        assert document.testzip() is None
        assert any(name.startswith('word/media/') for name in document.namelist())
        xml = etree.fromstring(document.read('word/document.xml'))
        assert 'Wheel smoke test.' in ''.join(xml.itertext())
        settings = etree.fromstring(document.read('word/settings.xml'))
        ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
        assert settings.xpath('string(w:themeFontLang/@w:eastAsia)', namespaces=ns) == 'zh-CN'
print('Installed package smoke test passed:', version('sphinxcontrib-docx'))

with tempfile.TemporaryDirectory() as directory:
    target = Path(directory) / 'preview project'
    executable = 'sphinx-docx-quickstart.exe' if sys.platform == 'win32' else 'sphinx-docx-quickstart'
    command = Path(sys.executable).with_name(executable)
    subprocess.run([str(command), str(target), '--language', 'zh_CN'],
                   check=True, capture_output=True, text=True)
    subprocess.run([sys.executable, '-I', '-m', 'sphinx', '-b', 'docx', '-W',
                    str(target / 'source'), str(target / 'build')],
                   check=True, capture_output=True, text=True)
    with zipfile.ZipFile(target / 'build' / 'preview.docx') as document:
        assert document.testzip() is None
        assert 'Hello, DOCX!' in document.read('word/document.xml').decode()
print('Installed quickstart command and generated project build passed')
