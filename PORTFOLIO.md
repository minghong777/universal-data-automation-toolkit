# Portfolio case study: Universal Data Automation Toolkit

**Candidate:** Ming-Hong Wei (魏名宏)  
**Education:** Computer Science, National Dong Hwa University  
**Target roles:** FinTech and Web3 business development, growth, and client relationship  
**Live demo:** [minghong-data-toolkit.streamlit.app](https://minghong-data-toolkit.streamlit.app/)  
**Repository:** [minghong777/universal-data-automation-toolkit](https://github.com/minghong777/universal-data-automation-toolkit)

This project shows that I can take a recurring operations problem, specify a usable workflow, implement it in Python, and explain both the result and the limits in language a non-technical stakeholder can review.

## The problem

Operations and client-support teams regularly receive CSV and Excel exports, JSON records, invoice PDFs, and batches of attachments. The usual workaround is manual cleanup: copy rows between spreadsheets, retype PDF tables, and rename files one by one. That work is slow, easy to get wrong, and risky when identifiers such as `001` lose leading zeros or when a scanned PDF is treated as if it contained extractable text.

Those teams often cannot run scripts. They need a browser tool with previews, clear errors, and downloads they can hand to the next person.

## Who benefits

- **Operations staff** who consolidate monthly reports and need a repeatable clean/merge step.
- **Finance-support and client-service staff** who convert files or pull text and tables from text-based PDFs.
- **Engineers and analysts** who currently receive ad-hoc cleanup requests and need a documented, testable baseline.

The public demo is for fictional or otherwise non-sensitive files. It is a portfolio demonstration, not a confidential-data service.

## What I built

A Streamlit application with four self-serve workflows. Each workflow offers fictional sample data or a non-sensitive upload, shows the original input, and lets the user download the result.

| Workflow | Business outcome |
|---|---|
| Clean & merge | Combine compatible CSV/XLSX exports, trim text, drop blank and exact duplicate rows, report missing values, then filter or sort before download. |
| Convert files | Turn CSV, one selected Excel worksheet, or compatible flat JSON into CSV or XLSX. Nested or malformed JSON is rejected with an explicit error. |
| Extract PDF | Preview the first page, extract existing text and detected tables, and flag pages with no text layer. OCR is not included. |
| Organize files | Preview prefix, find/replace, numbering, and extension or prefix-rule folders, then download a new ZIP. Originals are never renamed or overwritten. |

Safety and data-quality choices that matter to operations users:

- Spreadsheet values stay as text so identifiers such as `001` keep leading zeros.
- Missing facts stay visible; the tool does not invent replacements.
- Uploads are bounded by file size, batch size, file count, row/column limits, PDF page limits, and workbook archive checks.
- Filenames, ZIP destinations, and formula-like CSV text are validated or neutralized before download.
- Users confirm a rename plan before the ZIP download is enabled. Changing the plan resets that confirmation.

Processing modules are independent of the Streamlit interface and covered by automated tests. No paid API is required.

## Verified results

These outcomes come from the committed fictional samples and the same services the app uses:

- January CSV + February Excel: **6 rows become 4**; one blank row and one duplicate row are removed; `001` is preserved; one missing region remains in the report.
- Fictional invoice: **1 page**, existing text, and **1 detected table**, with a first-page visual preview.
- Scanned invoice sample: no fabricated text or table; an explicit warning that pages without a text layer may need OCR.
- Organizer: renamed copies and folders in a new ZIP; original file bytes unchanged.

Local automated checks: **70 tests passed, 0 failures**. Hosted sample/upload and two-session checks were last documented on 2026-10-22. Details: [VALIDATION.md](VALIDATION.md).

## Why this is relevant to BD, growth, and client roles

FinTech and Web3 teams sit between product, engineering, operations, and external partners. This project is evidence that I can:

- Translate a messy operational request into a scoped workflow with inputs, rules, and acceptance examples.
- Speak with engineers about Python modules, validation, tests, and deployment limits.
- Speak with business users about previews, downloads, privacy constraints, and what the tool will not do.
- Keep claims honest: no OCR, no live API connectors, no AI classification, and no confidential-data hosting.

The current application is a file-automation baseline. It does not yet call external APIs or classify documents with AI. Those would be separate, scoped follow-on pieces of work.

## Honest scope

This is a self-directed working sample using synthetic data. It demonstrates workflow design, Python implementation, testing, and stakeholder-facing documentation. It does not claim guaranteed business savings, perfect PDF recognition, unrestricted format support, production multi-tenant security, or paid client delivery.

Supported inputs are documented in the [README](README.md): CSV, `.xlsx` (one worksheet), flat JSON, text-layer PDFs, and arbitrary files for rename/ZIP only. Legacy `.xls`, encrypted workbooks, nested JSON, and OCR are outside the current scope.

## Review in about one minute

1. Open **Clean & merge** with sample data. Confirm six rows become four, `001` stays intact, and the missing region remains visible.
2. Open **Convert files** and export the customers JSON sample to CSV or Excel.
3. Open **Extract PDF**. Review the fictional invoice, then select `scanned_invoice.pdf` to see the no-text-layer warning.
4. Open **Organize files**, review the destination preview, confirm it, and download the ZIP.

Screenshots from the working application, using fictional samples only:

- `docs/screenshots/01-overview.png`
- `docs/screenshots/02-clean-merge.png`
- `docs/screenshots/03-convert.png`
- `docs/screenshots/04-pdf.png`
- `docs/screenshots/05-organizer.png`
- `docs/screenshots/06-ocr-warning.png`

## Privacy and deployment notes

Files travel to the hosting server. Sessions are separated at the application level, not by per-visitor containers. Excel temporary resources are cleaned after normal success or failure; instant secure erasure is not promised. See [PRIVACY.md](docs/PRIVACY.md) and [DEPLOYMENT.md](docs/DEPLOYMENT.md).
