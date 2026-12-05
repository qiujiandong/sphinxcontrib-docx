Development guide
=================

Run the following commands from the repository root. Create the project virtual
environment first if it does not exist:

.. code-block:: bash

   python -m venv .venv


The examples use a POSIX shell. On Windows, use ``.venv\Scripts\python.exe``
instead of ``.venv/bin/python``; Make targets also require GNU Make.

Development
-----------

Install development tools into the project virtual environment:

.. code-block:: bash

   .venv/bin/python -m pip install -r requirements-dev.txt
   make test PYTHON=.venv/bin/python
   make typecheck PYTHON=.venv/bin/python
   make check-style PYTHON=.venv/bin/python


Preview the HTML documentation with automatic rebuilding:

.. code-block:: bash

   make docs-live PYTHON=.venv/bin/python


Open http://127.0.0.1:8000 and edit ``docs/source``. Press Ctrl+C to stop.

Format template XML and relationship files, then regenerate the bundled DOCX:

.. code-block:: bash

   make format-style PYTHON=.venv/bin/python
   .venv/bin/python create_style_file.py


The formatter checks that XML content is preserved before replacing files.
It does not validate the OOXML schema.

Changelog and commits
---------------------

Use Conventional Commits, such as ``fix(images): handle invalid DPI`` or
``feat(language): add a font profile``. Scopes are optional. Mark incompatible
changes with ``!`` and explain them in a ``BREAKING CHANGE:`` footer.
Keep commits signed and include a signoff.

Generate the fork changelog after committing changes:

.. code-block:: bash

   make changelog


``cliff.toml`` configures git-cliff to generate ``CHANGELOG.rst`` from commits
after the fixed upstream baseline ``eaeb610``. Non-conventional messages and
unknown commit types cause generation to fail. ``CHANGELOG-legacy.rst`` retains
the upstream release notes. Release tags use the ``vX.Y.Z`` format.

Release checks
--------------

Update the version in ``setup.py`` and ``docs/source/conf.py``, commit the
changes, regenerate the changelog, and review it before preparing a release.
Use a fresh output directory for each version:

.. code-block:: bash

   make dist PYTHON=.venv/bin/python DISTDIR=dist/release-0.1.0
   make check-dist PYTHON=.venv/bin/python DISTDIR=dist/release-0.1.0


The isolated PEP 517 build creates a source archive and builds the wheel from
that archive. Twine strictly checks both distributions. Verify installation
from the reviewed wheel, including optional formula conversion:

.. code-block:: bash

   python -m venv .venv/release-smoke
   for wheel in dist/release-0.1.0/*.whl; do
     .venv/release-smoke/bin/python -m pip install "${wheel}[math]"
   done
   .venv/release-smoke/bin/python -I tests/smoke_install.py


The smoke test generates a DOCX with images, code, formulas, and Chinese
language settings using the installed package. CI runs these checks but does
not publish releases.

After reviewing the artifacts, explicitly upload to TestPyPI first, then PyPI:

.. code-block:: bash

   make upload-testpypi PYTHON=.venv/bin/python DISTDIR=dist/release-0.1.0
   make upload PYTHON=.venv/bin/python DISTDIR=dist/release-0.1.0


These targets validate existing artifacts without rebuilding them. PyPI and
TestPyPI require separate account credentials and project permissions. Keep
credentials outside the repository, retain all bundled license files, and do
not reuse a published version number.
