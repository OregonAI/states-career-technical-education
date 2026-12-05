type: Added

A shared reader for Excel workbooks (`src/xlsx_reader.py`, openpyxl 3.1.5 pinned in `requirements.txt`): every visible sheet in workbook order under a line naming it, each row that has text as one line with its cells joined by ' | ', formulas read as the result the workbook cached, merged cells written once, hidden sheets, rows and columns not read. A workbook with a formula that has no cached result, a macro workbook or a password-protected one is refused. A seed entry's `slice: {sheet: <name>}` reads one sheet.
