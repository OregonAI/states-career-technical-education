"""Mississippi: no hooks yet.

Mississippi's seed list (`_meta/sources/mississippi.yml`) holds no document: the Department of Education's host
refused the Fetcher (HTTP 403), the portal's 2024-2027 combined plan elects no Perkins, and no other official
Mississippi address was printed in the bytes fetched. Its entries are a stub and a watched portal page, which
need no reader. When a source becomes readable, its cleanup goes here as hooks (see src/states/__init__.py) and
the shared readers (`src.dol_portal`, `src.perkins_pdf`, `corpus_toolkit.html_reader`), with a test built from its real bytes
in `tests/mississippi/`.
"""
