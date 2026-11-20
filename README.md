# DIAN Document Processing System

A Windows desktop tool that connects to a browser-authenticated DIAN session, downloads electronic document packages, extracts XML files, calculates the VAT category, and stores the documents under organized folders.

The project is designed for non-technical users who need a repeatable document-processing workflow instead of manually navigating, downloading, and organizing files.

## Project Status

The core download and processing flow is implemented:

- Browser-session authentication through imported JSON cookies
- DIAN document pagination
- ZIP package downloads
- ZIP integrity validation
- Safe extraction with basic path traversal protection
- XML parsing
- IVA calculation and classification
- Tkinter desktop interface with live logs and progress
- Independent processing of already downloaded ZIP files

This repository contains a working desktop prototype. Packaging, automated tests, and some processing features are still incomplete.

## Implemented Capabilities

### Session Authentication

The application creates a `requests.Session`, loads cookies exported by the browser, and validates access against the DIAN portal.

The session is kept on the local machine. API credentials are not hard-coded in the application.

### DIAN Pagination

`DianAPI` requests pages from the DIAN document endpoint and tracks `recordsTotal` to continue until all available records for the configured date range have been collected.

### Download Management

`Downloader` retrieves ZIP packages by document tracking ID and stores them in `BACKEND/storage/zip`.

The current flow:

1. Loads the browser cookies.
2. Retrieves the DIAN antiforgery token.
3. Requests every matching document page.
4. Downloads each ZIP package.
5. Starts the local processing stage.

### XML Processing

`XMLReader` processes UBL-style XML elements, including tax amounts and legal monetary totals. It also calculates VAT percentages and identifies:

- `iva_19`
- `iva_5`
- `iva_0`
- `other`
- `unknown`

The processing module extracts XML files from downloaded ZIP archives and copies them into category folders under `storage/pdf`.

## Architecture

```mermaid
flowchart TD
    UI[Tkinter Desktop UI] --> PIPELINE[Pipeline Orchestrator]
    PIPELINE --> AUTH[Browser Cookie Authentication]
    AUTH --> API[DIAN HTTP API]
    API --> PAGES[Paginated Document Results]
    PAGES --> DOWNLOAD[ZIP Downloader]
    DOWNLOAD --> ZIP[Downloaded ZIP Files]
    ZIP --> EXTRACT[Secure ZIP Extraction]
    EXTRACT --> XML[XML Reader]
    XML --> CLASSIFY[VAT Classification]
    CLASSIFY --> OUTPUT[Category Output Folders]
```

## Project Structure

```text
main.py                         Application entry point
BACKEND/
  auth_cookies.py              Session and cookie handling
  dian_api.py                  Paginated DIAN API requests
  downloader.py                ZIP package download
  run_pipeline.py              Download and processing orchestrator
  config.py                    Date, pagination, and path configuration
  extractor/
    xml_reader.py              XML parsing and VAT calculation
  processor/
    run_processing.py          ZIP extraction and classification workflow
    classifier.py               PDF/XML classification support
    xml_to_csv.py               CSV export module under development
  state/
    runtime_state.py           Shared runtime state
  utils/
    logger.py                  Application logging
    retry.py                   Retry helpers
ui/
  app.py                       Tkinter application setup
  views/main_view.py           Main actions and progress UI
  components/                  Cookie input, logs, buttons, and progress
storage/
  zip/                         Downloaded ZIP packages
  pdf/                         Classified output folders
logs/                           Runtime logs
```

## Technology Stack

| Technology | Role |
|---|---|
| Python 3 | Application runtime |
| Tkinter | Desktop interface |
| Requests | HTTP session and DIAN API requests |
| XML ElementTree | UBL/XML invoice parsing |
| JSON | Browser cookie and configuration data |
| ZIPfile | Package integrity and extraction |
| Threading | Non-blocking desktop processing |

## Requirements

- Windows 10 or later
- Python 3.12 or later
- An active DIAN browser session
- Browser cookies exported as JSON
- Internet access
- `requests` installed

## Installation

Clone the repository:

```powershell
git clone https://github.com/AndresContreras1034/DIAN-Data-Pipeline-System.git
cd DIAN-Data-Pipeline-System
```

Create a virtual environment and install dependencies:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r BACKEND\requirements.txt
```

## Authentication

1. Sign in to the DIAN portal in your browser.
2. Export the active session cookies as JSON.
3. Start the application.
4. Paste the JSON into the authentication field.
5. Select **Guardar cookies**.

The cookies are written to `BACKEND/state/cookies.json`. This file is sensitive and must not be committed or shared.

> Keep exports temporary. Browser cookies may contain active authenticated session information.

## Running the Application

Start the desktop interface:

```powershell
python main.py
```

Use **Descargar** to run the complete download and processing flow, or **Procesar** to process ZIP files already stored locally.

Windows batch files are available inside `BACKEND` for alternate entry points.

## Configuration

Dates and page size are configured in `BACKEND/config.py`:

```python
START_DATE = "2026-03-01"
END_DATE = "2026-03-31"
PAGE_SIZE = 10
```

Update these values to match the desired document date range before running the pipeline.

## Output

The processing stage creates category folders under `storage/pdf`:

```text
storage/
  zip/
  pdf/
    iva_0/
    iva_5/
    iva_19/
    sin_iva/
```

Runtime information is written to:

```text
logs/run.log
logs/errors.log
```

## Known Limitations

- A browser-cookie export workflow is required; OAuth or a supported official API is not used.
- The configured date range is currently static.
- PDF classification support is present in separate modules, but the main tested output is XML organization and VAT folders.
- CSV export exists as a module under development and should not be described as complete until its field mapping and integration are validated.
- The repository has no automated test suite or CI workflow yet.
- Cookie and temporary files must be excluded from source control.
- DIAN portal changes may require updates to authentication, selectors, or API payloads.

## Troubleshooting

| Problem | Action |
|---|---|
| Session invalid or login detected | Export a fresh set of browser cookies and save them again |
| No documents found | Verify the configured date range and DIAN account access |
| HTTP or JSON response error | Review `logs/errors.log` and verify that the DIAN portal accepts the current session |
| ZIP extraction fails | Confirm that the downloaded file is valid and not an HTML login response |
| Invalid XML | Check the source package and the XML namespace parsing |

## Security

- Never commit browser cookies or session exports.
- Never share `cookies.json` or log files containing session data.
- Run the application only with data you are authorized to download.
- Review downloaded data and logs before publishing repository changes.
