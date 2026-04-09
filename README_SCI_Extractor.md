# SCI Extractor

This starter script scans a folder of PDFs, extracts the common SCI-02 fields, maps SCI-57 into the same schema where possible, and writes an Excel workbook you can upload to Google Sheets.

This folder now also includes a GitHub-ready Streamlit app:

- `app.py`
- `app/`
- `DEPLOYMENT.md`

## Files

- `extract_sci_forms.py`
- `requirements.txt`
- `SCI_Extraction_Template.xlsx`

## Default input folder

The script currently points to:

`C:\Users\areai\Desktop\web`

If your real PDFs are in a different folder, pass it with `--input-dir`.

## Install

```powershell
pip install -r requirements.txt
```

## Run

```powershell
python extract_sci_forms.py --input-dir "C:\path\to\your\pdfs" --output "C:\path\to\SCI_Extracted_Output.xlsx"
```

## Upload to Google Sheets

Your current Google Sheet ID is:

`1VaTmRLlYBdGEqtTADI0eALMyDekSROFkurFIuO-5VLU`

To upload rows directly:

1. Create a Google service account in Google Cloud.
2. Download the service account JSON key.
3. Share your Google Sheet with the service account email as Editor.
4. Run:

```powershell
python upload_to_google_sheets.py --excel "C:\path\to\SCI_Extracted_Output.xlsx" --creds "C:\path\to\service-account.json" --spreadsheet-id "1VaTmRLlYBdGEqtTADI0eALMyDekSROFkurFIuO-5VLU"
```

## Current limitations

- This version reads the PDF text layer only.
- Clean typed PDFs can work reasonably well.
- Image-only scans and handwritten fields will usually need OCR before extraction.
- Aadhaar and scan number are extracted with simple pattern matching, so they should be reviewed manually.
- The web app is ready for deployment, but it still uses text-layer extraction only in this version.

## Recommended next upgrade

If many files are scanned images, add OCR first using one of these:

- Google Document AI
- Tesseract OCR
- Azure Document Intelligence

Then feed the OCR text into the same column mapping logic already in the script.
