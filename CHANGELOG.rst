Changelog
=========

Fork changes generated from Conventional Commits by git-cliff.
Earlier release notes are preserved in ``CHANGELOG-legacy.rst``.

v0.1.0 (2026-12-05)
--------------------------------------------------------------------------------

Features
****************************************

* **language:** apply document language to DOCX defaults and theme settings (``437857d``)
* **extension:** expose sphinxcontrib.docx as the Sphinx extension name (``f76bf8b``)
* **quickstart:** scaffold a minimal DOCX preview project (``5889680``)
* **writer:** add option to hide section numbers (``eeb4a1e``)
* **writer:** hide subtoctrees relative to each DOCX root (``adaa9aa``)
* **tables:** make caption placement configurable (``2326d95``)


Fixes
****************************************

* **builder:** propagate failures when assembling child documents (``0a448b1``)
* **builder:** handle empty output filenames without crashing (``3753882``)
* **images:** handle scalar image DPI and reject nonpositive values (``2f19eba``)
* **builder:** match the Sphinx builder write interface (``fa98c1e``)
* **metadata:** clarify XML tree types and validate document metadata (``7e14efb``)
* **writer:** clarify writer node types and guard optional content operations (``7560982``)
* **build:** use the setuptools build command and check packaging scripts (``02ba8b0``)
* **templates:** handle templates without optional footnote or numbering parts (``fccb479``)
* **numbering:** resolve inherited numbering paths relative to the document directory (``9679370``)
* **build:** generate the style template through the compatible build_py hook (``f13ac51``)
* **tables:** preserve zero table margins when inheriting missing values (``3f75ad7``)
* **writer:** correct em lengths for the assumed twelve-point body font (``b754960``)
* **build:** honor the selected Python interpreter in build and upload commands (``0b1a529``)
* **footnotes:** reuse footnote identifiers for repeated references (``9f577be``)
* **metadata:** report invalid document properties without aborting classification (``5e3e3b2``)
* **templates:** skip already visited template relationship targets (``80a1514``)
* **footnotes:** use the valid separator type when preparing footnotes (``ce8a933``)
* **templates:** recognize both Custom XML namespace forms in cover templates (``5dbc522``)
* **fonts:** fix template font overrides and documentation build warnings (``0064e56``)
* **styles:** preserve inherited paragraph and code block indentation (``ca3d912``)
* **tables:** emit fixed layout for explicitly sized tables (``1544b31``)
* **highlight:** inherit code block backgrounds from template styles (``3424569``)


Documentation
****************************************

* **fonts:** document reusable Chinese and Latin font templates (``231611d``)
* **release:** document the fork release and upload procedure (``f38a167``)
* **license:** add fork maintainer copyright notice (``fc2ed0e``)
* **config:** simplify Sphinx documentation configuration (``9148f46``)
* **config:** update documentation configuration to use the fork name (``35f24d2``)
* document fork maintenance and reorganize the introduction (``d80847b``)
* **license:** add maintainer copyright to documentation (``f582f15``)
* clarify upstream project relationships in the introduction (``a820365``)
* clarify rubric behavior and current image limitations (``ccdb582``)
* **changelog:** keep only upstream releases in the legacy archive (``35f6a67``)
* **changelog:** clarify the origin of legacy release notes (``faab5ca``)
* rewrite README in Markdown and separate the development guide (``e8bd566``)
* remove the introduction screenshot (``05b72a4``)
* streamline quick start and consolidate configuration guidance (``38ca836``)
* split configuration and development guides into dedicated pages (``aa7df28``)
* fix the README configuration reference link (``4fc5c32``)
* replace legacy "Docxbuilder" product name throughout docs (``ec17a29``)
* add project badges and link to published documentation (``8184231``)


Refactoring
****************************************

* **BREAKING CHANGE:** **package:** move implementation and templates into sphinxcontrib.docx (``3f0904b``)


Tests
****************************************

* separate regression tests from TestPyPI uploads (``93f5ecd``)
* **toc:** add TOC field structure and update_fields regression tests (``3f8ebc9``)


Build
****************************************

* **templates:** add safe XML formatting checks for DOCX templates (``4220d49``)
* **package:** prepare independent sphinxcontrib-docx fork metadata (``735f592``)
* **BREAKING CHANGE:** **deps:** align supported Python and Sphinx versions with the tested baseline (``243da30``)
* **release:** build and validate release artifacts with PEP 517 tools (``cf7e0c0``)
* **metadata:** add maintainer email to package metadata (``88ab3dd``)
* **docs:** add live documentation preview with sphinx-autobuild (``4a3718f``)
* **BREAKING CHANGE:** **deps:** require Python 3.11 and support Sphinx 4.2 or later (``ad2a8a4``)


CI
****************************************

* add a documented compatibility matrix and update Read the Docs (``8baabc9``)
* **types:** run reproducible Pyright checks locally and in CI (``7765352``)
* **package:** verify installed release wheels in CI (``f55c443``)
* **workflow:** add conditional PyPI publishing for develop and tags (``5b08662``)
* **docs:** build and deploy Sphinx documentation to GitHub Pages (``2ed6dea``)


Maintenance
****************************************

* **deps:** remove unused Read the Docs configuration and six dependency (``6ab383e``)
* **changelog:** manage fork history with git-cliff (``5b7c158``)

