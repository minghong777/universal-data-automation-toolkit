# Universal Data Automation Toolkit

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://minghong-data-toolkit.streamlit.app/)

**Live Demo:** [https://minghong-data-toolkit.streamlit.app/](https://minghong-data-toolkit.streamlit.app/)

Operations, finance-support, and client-service teams often clean monthly sales spreadsheets, copy text and tables out of invoice PDFs, and rename or package inconsistently named attachments by hand. Those people usually do not write Python, so the work is slow, easy to get wrong, and risky when identifiers such as `001` lose leading zeros or a scanned PDF is treated as extractable text.

Universal Data Automation Toolkit turns those repetitive file tasks into four self-serve browser workflows. Users review the original files, inspect the result, and download CSV, Excel, TXT, or ZIP. Original uploads are never renamed or overwritten, and missing values stay visible instead of being filled in.

Built by **Ming-Hong Wei (魏名宏)** for FinTech and Web3 Business Development, Growth, and Client Relationship roles. GitHub: [minghong777](https://github.com/minghong777).

This independent portfolio project uses synthetic data and is not a claim of paid client work. See the [portfolio case study](PORTFOLIO.md), [business use cases](CLIENT_USE_CASES.md), and [sample files](samples/README.md).

**Spreadsheet cleaning — review inputs and results before downloading.**

![Spreadsheet cleaning preview](docs/screenshots/02-clean-merge.png)

<details>
<summary>View format conversion and PDF extraction</summary>

**Format conversion**

![Flat JSON conversion with CSV and Excel exports](docs/screenshots/03-convert.png)

**PDF extraction**

![Text-based PDF extraction and detected tables](docs/screenshots/04-pdf.png)

</details>

More captures and capture notes: [docs/screenshots](docs/screenshots/README.md).

## Verified features

- **Clean & merge** CSV/XLSX files with automatic UTF-8, UTF-8-SIG, and Big5/CP950 detection, safe Chinese filenames, and interactive bilingual/fuzzy column mapping for slightly different headers.
- **Operations & column quality** reports cover merge results and column fill rates, with downloadable Markdown and CSV Data Quality Reports.
- **Convert files** from CSV, one selected Excel worksheet, or compatible flat JSON records to CSV or XLSX.
- **Extract PDF** existing text and detected tables, plus structured invoice/receipt fields (number, date, total amount, currency, and tax ID); flag pages with no text layer. OCR is not included.
- **Organize files** with prefix, find/replace, numbering, and extension or prefix-rule folders, then download a new ZIP.
- **Safety guards** for size and count limits, filename and path checks, workbook archive checks, formula-like CSV protection, and leading-zero ID preservation by keeping spreadsheet values as text.
- Every workflow offers **Try with sample data** and **Upload your own files**. No account, API key, paid API, or database is required.
- Realistic multi-channel samples include Shopify, Shopee, and B2B exports, Taiwan/APAC customers, and an invoice PDF.

The public demo is for non-sensitive test files. Read the [data-handling limitations](docs/PRIVACY.md) before using your own files.

## Verified sample results

These outcomes use fictional samples and the same services the app uses:

- Combining `sales_january.csv` and `sales_february.xlsx` turns **6 input rows into 4** after one blank row and one duplicate row are removed.
- Order ID `001` keeps its leading zeros. One missing region stays visible instead of being filled in.
- The fictional invoice PDF yields existing text and **1 detected table**.
- A scanned/image-only PDF is flagged because it has no text layer. **OCR is not included.**
- The file organizer previews prefixes, find/replace, numbering, and folder rules, then downloads a **new ZIP**. Source files stay unchanged.
- Local automated checks: **88 tests passed, 0 failures**. Details: [VALIDATION.md](VALIDATION.md).

## Architecture

```mermaid
flowchart LR
  Samples[samples/input] --> UI[app.py Streamlit UI]
  Uploads[Browser uploads] --> UI
  UI --> Safety[toolkit/safety.py]
  Safety --> Tabular[toolkit/tabular.py]
  Safety --> PDF[toolkit/pdf.py]
  Safety --> Files[toolkit/files.py]
  Tabular --> Downloads[toolkit/downloads.py]
  PDF --> Session[toolkit/session.py]
  Files --> Downloads
  Session --> UI
  Downloads --> UI
```

`app.py` is the Streamlit interface for sample mode, upload mode, and session controls. `toolkit/safety.py` validates names, sizes, and workbook archives before `toolkit/tabular.py`, `toolkit/pdf.py`, and `toolkit/files.py` clean, convert, extract, or package files. PDF results stay in the current session; CSV, Excel, TXT, ZIP, and PDF preview images are delivered inline to that browser session.

| Path | Role |
| --- | --- |
| `app.py` | Streamlit UI with samples and uploads |
| `toolkit/` | Processing, session state, and inline download services |
| `tests/` | Service, safety, and Streamlit AppTest checks |
| `samples/input/` | Fictional CSV, XLSX, JSON, and PDFs |
| `samples/output/` | Outputs generated by the actual services |
| `scripts/` | Browser smoke test and release review helper |

The application currently has no live API connectors, email ingestion, OCR, or AI classification.

## Workflows

| Workflow | What it does | Download |
| --- | --- | --- |
| Clean & merge | Merge compatible CSV/XLSX exports, trim text, drop blank and exact duplicate rows, report missing values, then filter or sort | CSV or Excel |
| Convert files | Convert CSV, one selected `.xlsx` worksheet, or compatible flat JSON to a spreadsheet. Nested JSON and malformed files produce validation errors | CSV or Excel |
| Extract PDF | Preview the first page, extract existing text and detected tables, and flag pages with no text layer | TXT, CSV, Excel, or table ZIP |
| Organize files | Preview prefix, find/replace, numbering, and folder rules, confirm the plan, then package renamed copies | ZIP |

1. **Consolidate monthly sales exports:** use the supplied sales samples. Six input rows become four after one blank and one duplicate row are removed. ID `001` remains intact, and one missing region remains visible.
2. **Prepare data for spreadsheet review:** use the customers JSON sample or a selected XLSX worksheet.
3. **Reduce copying from text-based invoices:** the fictional invoice contains one detectable table and text. Select `scanned_invoice.pdf` in the sample dropdown to see the no-text-layer warning.
4. **Prepare consistently named attachments:** inspect the destination preview, confirm it, and download a new ZIP. Changing the plan resets confirmation.

## Safety and privacy

| Control | Limit or behavior |
| --- | --- |
| File size | 10 MiB per file |
| Batch size | 30 MiB per batch |
| File count | 30 files |
| Tabular rows | 100,000 data rows |
| Columns | 200 |
| PDF pages | 100 |
| Extracted text | 2 million characters |
| Output size | 30 MiB per output |
| Excel XML | DefusedXML hardens workbook parsing |
| Workbook archives | Entry-count, expanded-size, and compression-ratio checks |
| CSV export | Formula-like text, including headers, is prefixed with an apostrophe |
| Identifiers | Spreadsheet values stay as text so IDs such as `001` keep leading zeros |
| Source files | Uploads are never renamed or overwritten; archives are not extracted |

Application code does not intentionally persist uploads or put outputs in shared folders. PDF results are retained only in the current session. Public visitors share a server process, not isolated containers. File limits are not a malware sandbox or a hard per-user resource quota. This public demo has no client authentication, durable storage, compliance certification, or independent penetration test. See [PRIVACY.md](docs/PRIVACY.md).

## Data rules and limitations

| Input or export | Rule |
| --- | --- |
| CSV | UTF-8 or UTF-8-BOM, comma delimiter, consistent row widths, unique nonempty first-row headers. Values stay as text. CSV numbers sort lexically; numeric filters explicitly parse values. |
| Excel | `.xlsx` and one selected worksheet only. Legacy `.xls`, macros, encrypted workbooks, and complex merged-header layouts are unsupported. Formulas become literal text and are never recalculated. Numeric IDs that already lost leading zeros cannot be recovered. |
| Merge / cleaning | Identical column sets are required. Header collisions after normalization are rejected. Duplicates mean exact whole-row matches after selected transformations. Missing facts are not filled in. |
| JSON | Nonempty arrays of flat objects with identical keys. Nested structures, repeated keys, invalid constants, and inconsistent schemas are rejected. |
| PDF | Existing text layers only. No OCR, handwriting recognition, layout guarantees, or universal table extraction. Review results against the original. |
| Exports | XLSX stores text literally and enforces Excel's 32,767-character cell limit. Long PDF text can still be downloaded as TXT/CSV. |
| File organization | Operations affect uploaded copies. Unsafe paths and case-insensitive destination collisions are rejected. |

## Local quick start

Repository: [minghong777/universal-data-automation-toolkit](https://github.com/minghong777/universal-data-automation-toolkit).

Use **Python 3.12** to match the verified environment. The source targets Python 3.11+, but other versions have not been validated with this release's full dependency snapshot.

```bash
git clone https://github.com/minghong777/universal-data-automation-toolkit.git
cd universal-data-automation-toolkit
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

Open **http://127.0.0.1:8501**. Stop the server with **Ctrl+C**. Every workspace includes fictional sample data and requires no account or API key.

Ubuntu 22.04's default Python 3.10 is too old. Install a separate interpreter using uv rather than replacing the system Python:

```bash
python3 -m pip install --user uv
"$HOME/.local/bin/uv" python install 3.12
"$HOME/.local/bin/uv" venv --python 3.12 .venv
"$HOME/.local/bin/uv" pip install --python .venv/bin/python -r requirements-lock.txt
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

For externally managed system Python installations that reject `pip --user`, install uv using its [official installation instructions](https://docs.astral.sh/uv/getting-started/installation/).

1. Select a workflow in the sidebar.
2. Choose **Try with sample data** or **Upload your own files**.
3. Review original data or the first-page PDF preview, then the results.
4. Download CSV, Excel, TXT, or ZIP as applicable.
5. Click **Clear my session** when finished.

Both modes are enabled by default locally and on Community Cloud. An owner can set `TOOLKIT_ALLOW_UPLOADS=false` to temporarily disable uploads. Files are uploaded to the hosting server. Use non-sensitive test files only.

## Tests

```bash
.venv/bin/python -m pytest -q
.venv/bin/python generate_samples.py
.venv/bin/python scripts/release_check.py
```

The automated suite passes **70 tests, zero failures**. The sample generator regenerates only predefined fictional fixtures under `samples/`. The release check reviews Git candidate files and nested sample archives. Tests rebuild generated fixtures in a temporary directory rather than overwriting committed samples. See [VALIDATION.md](VALIDATION.md) and [RELEASE_REVIEW.md](docs/RELEASE_REVIEW.md).

Optional real-browser testing uses Playwright:

```bash
.venv/bin/python -m pip install -r requirements-browser.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python scripts/browser_smoke.py
```

Run the browser script with `--uploads` to exercise real fictional-file uploads, and run `scripts/browser_sessions.py` to check two independent sessions, clearing, malformed uploads, and unchanged ZIP content.

## Streamlit Community Cloud deployment

**Live Demo:** [https://minghong-data-toolkit.streamlit.app/](https://minghong-data-toolkit.streamlit.app/)

The demo is hosted on Streamlit Community Cloud and may take a moment to wake after inactivity. No secrets or API keys are required.

1. Push this repository to GitHub and sign in to Streamlit Community Cloud.
2. Create an app from `minghong777/universal-data-automation-toolkit`, branch `main`, with `app.py` as the entry point.
3. Keep Python **3.12** to match validation. Dependencies are supplied by root `requirements.txt`.
4. Open the live demo, use fictional samples or non-sensitive test files, and review the [deployment checklist](docs/DEPLOYMENT.md).

Last documented hosted verification: 2026-10-22, using fictional samples/uploads and two independent browser sessions. See [VALIDATION.md](VALIDATION.md) and [PUBLISHING.md](docs/PUBLISHING.md).

## License

Source is **AGPL-3.0-or-later**; see [LICENSE](LICENSE). PyMuPDF has an AGPL/commercial licensing model. Review the intended distribution or hosting arrangement before adapting this stack for a closed-source deliverable; a different PDF library or commercial license may be appropriate. [Upstream licensing information](https://pymupdf.readthedocs.io/en/latest/about.html#license-and-copyright).
