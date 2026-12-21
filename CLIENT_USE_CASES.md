# Business use cases

This portfolio application helps non-technical operations teams complete common file tasks in a browser. The table below maps **implemented** features to operational problems. It does not claim paid client work, measured savings, or unimplemented extensions.

| Operational problem | What the tool does today | What a reviewer can verify |
|---|---|---|
| Monthly CSV and Excel exports have messy headers, blank rows, or duplicates | Merge compatible files, standardize headers, trim text, remove empty/duplicate rows, report missing values, filter and sort | Sample sales files: 6 rows become 4; `001` keeps leading zeros; one missing region stays visible |
| A downstream spreadsheet review needs CSV or Excel, but the source is JSON or another workbook | Convert CSV, one selected `.xlsx` worksheet, or compatible flat JSON to CSV/XLSX | Customers JSON sample exports cleanly; nested JSON and malformed CSV produce validation errors |
| Staff retype text-based invoices into a spreadsheet | Extract existing PDF text and detected tables; flag pages with no text layer | Fictional invoice: text plus one detected table. Scanned sample: warning only. **OCR is not included** |
| Attachments have inconsistent names or need simple folder grouping | Preview prefix, find/replace, numbering, and extension or prefix-rule folders, then download a new ZIP | Original files stay unchanged; confirmation is required before download |
| Users cannot run Python locally | Streamlit workflows with sample mode, upload mode, previews, and downloads | Live demo and local run instructions in the README |
| A one-off script is hard to trust or reuse | UI-independent modules, pytest coverage, documented limits | 70 automated tests; 0 failures; processing code lives in `toolkit/` |

## How to scope a similar operations request

Start with one input source, one rule set, and one expected output. Example: “Merge two fixed-format CSV files, remove exact duplicate rows, export Excel, and list rows with a missing region.”

This application currently removes **exact whole-row duplicates**. Deduplicating by email or order ID would need an explicit keep-rule and is not implemented.

Before treating a workflow as production-ready, collect sample files, confirm volume, column formats, duplicate rules, missing-value handling, and one expected result. Keep one-off cleanup, scheduled jobs, authenticated hosting, and ongoing maintenance as separate scopes. Do not assume every PDF or every spreadsheet layout can be processed automatically.

## Current boundaries

The application is a useful baseline for later integration work, but it currently has:

- no live API connectors
- no email or CRM account ingestion
- no real-time data sources
- no OCR or AI classification
- no automatic upload to third-party systems

Those items would be new work, specified and tested separately. See the [README limitations](README.md#data-rules-and-limitations) and [PRIVACY.md](docs/PRIVACY.md).
