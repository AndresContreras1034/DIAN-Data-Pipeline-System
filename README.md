# DIAN Invoice Downloader & Processor

A desktop tool that automatically downloads, extracts, and classifies your electronic invoices from the DIAN portal — organized by VAT rate and exported as PDFs and CSV files.

---

## What It Does

1. **Connects to DIAN** using your browser session (no passwords stored).
2. **Downloads** all available electronic invoices as ZIP packages.
3. **Extracts and reads** the XML files inside each package.
4. **Classifies** every invoice by VAT rate: `0%`, `5%`, `19%`, or `No VAT`.
5. **Exports** the results as:
   - Organized **PDF files**, sorted into folders by VAT category.
   - A **CSV file** with all invoice data in a single spreadsheet.

---

## Requirements

- Windows 10 or later
- Python 3.12+ installed
- A browser extension that exports your DIAN session cookies (provided separately)

---

## How to Use

### Step 1 — Export your DIAN session cookies

1. Log in to the DIAN portal normally in your browser.
2. Open the cookie exporter extension and copy your session cookies.
3. Paste them into the application when prompted.

### Step 2 — Run the tool

**Option A — Graphical interface (recommended)**

Double-click `main.py` or run it from your terminal:

```bash
python main.py
```

The interface will guide you through the process and show a live progress log.

**Option B — Batch script**

Double-click `ejecutar.bat` to run the full pipeline automatically without opening the interface.

### Step 3 — Get your results

Once finished, find your files in the `storage/` folder:

```
storage/
├── pdf/
│   ├── iva_0/        ← Invoices with 0% VAT
│   ├── iva_5/        ← Invoices with 5% VAT
│   ├── iva_19/       ← Invoices with 19% VAT
│   ├── iva_sin_iva/  ← Exempt invoices
│   └── sin_iva/      ← No VAT invoices
└── (CSV export)
```

---

## Project Structure

```
├── main.py                  ← Main entry point
├── BACKEND/
│   ├── auth.py              ← Session authentication
│   ├── downloader.py        ← Invoice downloader
│   ├── paginator.py         ← DIAN portal pagination
│   ├── run_pipeline.py      ← Full pipeline orchestrator
│   ├── extractor/           ← ZIP and XML extraction
│   ├── processor/           ← Classification and CSV export
│   ├── api/                 ← Internal API layer
│   └── utils/               ← Logging, retries, HTTP helpers
├── ui/                      ← Graphical interface
│   ├── app.py
│   ├── components/          ← Buttons, progress bar, log panel
│   └── views/
└── storage/                 ← Output folder (PDFs + CSV)
```

---

## Troubleshooting

| Problem | Solution |
|---|---|
| "Session expired" or download fails | Re-export your cookies from the browser and paste them again |
| No invoices downloaded | Make sure you are logged into the DIAN portal before exporting cookies |
| Application doesn't open | Verify Python 3.12+ is installed and run `pip install -r BACKEND/requirements.txt` |

---

## Notes

- Your credentials are **never stored**. The tool only uses a temporary browser session.
- Cookies expire after some time. If the tool fails mid-run, simply re-export them and try again.
- Check `logs/run.log` for a detailed activity history and `logs/errors.log` for any issues.
