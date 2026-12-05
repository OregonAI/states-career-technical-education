type: Fixed

Toolkit v1.40.0 adopted: Excel workbooks are read by the toolkit's shared reader (this repo's copy is gone; all 19 workbook texts re-derive byte for byte), and a re-fetch that brings changed bytes now advances `retrieved` and replaces the stale text, where before it left both behind. No document changed.
