---
schema_version: 1
corpus: states-career-technical-education
jurisdiction: new-jersey
id: nj-cip-code-merge-chart
title: CIP Code Merge Chart
doc_type: procedure
citation: NJDOE Office of Career Readiness, CIP Code Merge Chart
authority_level: ''
issuing_body: New Jersey Department of Education (NJDOE), Office of Career Readiness
source_url: https://www.nj.gov/education/cte/secondary/docs/CIP_Code_Merges.xlsx
source_format: xlsx
retrieved: '2026-12-05'
source_sha256: f05cda6f4d308bbb59edc135cfd2a7ae80ee9f82231c296a02b805daa8bc5161
effective_date: null
source_version: ''
status: current
content_mode: verbatim
conversion_notes: 'Text read from the Excel workbook (.xlsx) with openpyxl (the toolkit''s corpus_toolkit.xlsx_to_text):
  every visible sheet in workbook order, each under a line naming the sheet as the workbook names it (spaces
  around the name dropped). Each row that has text is one line, its cells joined by '' | '' (a row with
  no text is left out; an empty cell between two filled ones is kept so columns stay aligned); a merged
  cell is written once, where the merge starts. Cell text is as the workbook stores it, whitespace inside
  a cell collapsed to one space; a formula is read as the result the workbook cached, never as the formula;
  numbers follow their cell''s format where it is a plain decimal, zero-padded, thousands-separated, dollar
  or percent format (any other number format shows the stored number); a date is written as its cell''s
  format shows it where that format is only year, month and day (such as m/d/yyyy or mm-dd-yy), otherwise
  in ISO form (YYYY-MM-DD, with the time of day only when the cell has one). A hidden sheet that holds
  text is mirrored after the visible sheets, under a line ''Sheet (hidden in the workbook): <name>''.
  Hidden rows and hidden columns are not read. No hidden row or column held text. Comments, pictures,
  charts, headers and footers are not read.'
last_verified: ''
verified_by: ''
maintainer: ''
relationships:
  implements: []
  implemented_by: []
  references_external: []
  related: []
  supersedes: []
tags:
- program-approval
- programs-of-study
- level-secondary
---

> **NON-AUTHORITATIVE.** This is a convenience copy for machine reading. The official text is published at the source URL above. Verify at source before relying on it.

# CIP Code Merge Chart (NJDOE Office of Career Readiness, CIP Code Merge Chart)

## At a glance

The CIP codes NJDOE merged into other codes in the allowable CTE program list.

## Full text

CIPCodes_Merges
This worksheet contains one table spanning columns A through F with row 3 as the header row. The table 1 represents the Classification of Instructional Program (CIP) codes that the Office of Career Readiness will be merging as of the 2023-2024 academic year.
CIP Codes Merging as of the 2023-2024 Academic Year
CIP Code | Career Cluster® | Program Name | CIP Code(s) Merging Into | Career Cluster Merging Into | Program Name (s)
100301 | Arts, Audio-Video Technology & Communications | Graphic Communications, General | 100302 | Arts, Audio-Video Technology & Communications | Printing Management
110803 | Information Technology | Computer Graphics | 100304 | Information Technology | Animation, Interactive Technology, Video Graphics and Special Effects
111006 | Information Technology | Computer Support Specialist | 110901, 111001, 110701, or 140901 | Information Technology | Computer Systems Networking and Telecommunications, System Administration/Administrator, Computer Science, or Computer Engineering, General
120508 | Hospitality & Tourism | Institutional Food Workers | 120505 | Hospitality & Tourism | Food Preparation/Professional Cooking/Kitchen Assistant
120509 | Agriculture, Food & Natural Resources | Culinary Science/Culinology | Discuss with Hospitality & Tourism Career Cluster Specialist | Hospitality & Tourism | Discuss with Hospitality & Tourism Career Cluster Specialist
150501 | Manufacturing | Heating, Ventilation, Air Conditioning and Refrigeration Engineering Technology/Technician | 470201 | Architecture and Construction | Heating, Air Conditioning, Ventilation and Refrigeration Maintenance Technology/Technician (HAC, HACR, HVAC, HVACR)
150614 | Manufacturing | Welding Engineering | 480508 | Manufacturing | Welding Technology/Welder
150801 | Manufacturing | Aeronautical/Aerospace Engineering Technology/Technician | 490101 | Manufacturing | Aeronautics/Aviation/Aerospace Science and Technology, General
151202 | Manufacturing | Computer Technology/Computer Systems Technology | Discuss with Information Technology Career Cluster Specialist | Information Technology | Discuss with Information Technology Career Cluster Specialist
190905 | Marketing | Apparel and Textile Marketing Management | 521401 | Marketing | Marketing/Marketing Management, General
261201 | Health Science | Biotechnology | 260102 | Science, Technology, Engineering & Mathematics (STEM) | Biomedical Sciences, General
430102 | Law, Public Safety, Corrections & Security | Corrections | 430103 | Law, Public Safety, Corrections & Security | Criminal Justice/Law Enforcement Administration
480701 | Manufacturing | Woodworking, General | 480703 | Manufacturing | Cabinetmaking and Millwork/Millwright
500908 | Arts, Audio-Video Technology & Communications | Voice and Opera | 500913 | Arts, Audio-Video Technology & Communications | Music Technology
510603 | Manufacturing | Dental Laboratory Technology/Technician | Discuss with Health Science Career Cluster Specialist | Health Science | Discuss with Health Science Career Cluster Specialist
510703 | Health Science | Health Unit Coordinator/Ward Clerk | 510000 | Health Science | Health Services/Allied Health/Health Sciences, General
510710 | Health Science | Medical Office Assistant/Specialist | 510000 or 510802 | Health Science | Health Services/Allied Health/Health Sciences, General, or Clinical/Medical Laboratory Assistant
510716 | Health Science | Medical Admin./Executive Assistant & Medical Secretary | 510000 | Health Science | Health Services/Allied Health/Health Sciences, General
513902 | Health Science | Nursing Assistant/Aide & Patient Care Assistant | 510000 | Health Science | Health Services/Allied Health/Health Sciences, General
520302 | Finance | Accounting technology/Technician & Bookkeeping | 520301 | Finance | Accounting
520803 | Finance | Banking & Financial Support Services | 520801 | Finance | Finance, General
521902 | Marketing | Fashion Merchandising | 521902 | Marketing | Fashion Merchandising
521910 | Hospitality & Tourism | Hospitality & Recreation Marketing Operations | 520909 | Hospitality & Tourism | Hotel, Motel, and Restaurant Management
010307 | Agriculture, Food & Natural Resources | Horse Husbandry/Equine Science and Management | 010901 | Agriculture, Food & Natural Resources | Animal Sciences, General
010308 | Agriculture, Food & Natural Resources | Agroecology and Sustainable Agriculture | 010000 | Agriculture, Food & Natural Resources | Agriculture, General
010504 | Agriculture, Food & Natural Resources | Dog/Pet/Animal Grooming | 010901 | Agriculture, Food & Natural Resources | Animal Sciences, General
010603 | Agriculture, Food & Natural Resources | Ornamental Horticulture | 010601 | Agriculture, Food & Natural Resources | Applied Horticulture/Horticulture Operations, General
010604 | Agriculture, Food & Natural Resources | Greenhouse Operations & Management | 010601 | Agriculture, Food & Natural Resources | Applied Horticulture/Horticulture Operations, General
010608 | Agriculture, Food & Natural Resources | Floriculture/Florist Operations and Management | 010601 | Agriculture, Food & Natural Resources | Applied Horticulture/Horticulture Operations, General
010999 | Agriculture, Food & Natural Resources | Animal Sciences, Other | 010901 | Agriculture, Food & Natural Resources | Animal Sciences, General
040901 | Architecture & Construction | Architectural Technology/Technician | 151303 | Architecture & Construction | Architectural Drafting and Architectural CAD/CADD
090903 | Marketing | Advertising | 521401 | Marketing | Marketing/Marketing Management, General
end of worksheet

## Curator notes

Text read from the Excel workbook (.xlsx) with openpyxl (the toolkit's corpus_toolkit.xlsx_to_text): every visible sheet in workbook order, each under a line naming the sheet as the workbook names it (spaces around the name dropped). Each row that has text is one line, its cells joined by ' | ' (a row with no text is left out; an empty cell between two filled ones is kept so columns stay aligned); a merged cell is written once, where the merge starts. Cell text is as the workbook stores it, whitespace inside a cell collapsed to one space; a formula is read as the result the workbook cached, never as the formula; numbers follow their cell's format where it is a plain decimal, zero-padded, thousands-separated, dollar or percent format (any other number format shows the stored number); a date is written as its cell's format shows it where that format is only year, month and day (such as m/d/yyyy or mm-dd-yy), otherwise in ISO form (YYYY-MM-DD, with the time of day only when the cell has one). A hidden sheet that holds text is mirrored after the visible sheets, under a line 'Sheet (hidden in the workbook): <name>'. Hidden rows and hidden columns are not read. No hidden row or column held text. Comments, pictures, charts, headers and footers are not read.
