type: Changed

Missouri's two chapter PDFs (5 CSR 20-200 and 20-400) are accounted for by the ligature-glyph check: the wide "t" and "f" glyphs it finds are the small capitals of the footer's "JOHN R. ASHCROFT" (the font's encoding names them /t.sc and /f.sc), the text layer holds the name whole, and a clearance is recorded for each file with the evidence. The columns reader (`pdf_pages.read_running_columns`) now runs the shared ligature-glyph check and refuses a replacement character (U+FFFD) in the text layer, as every other PDF reader does. No document's text changes.
