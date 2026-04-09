# Deployment Guide

## Repo structure

- `app.py`: Streamlit web app
- `app/`: shared extraction and Google integration code
- `extract_sci_forms.py`: batch extractor script
- `upload_to_google_sheets.py`: Excel-to-Sheets uploader

## Recommended hosting

- Streamlit Community Cloud for a quick demo
- Render for more control
- Google Cloud Run later if you want a stronger production setup

## Required environment variables

- `GOOGLE_SHEET_ID`
- `GOOGLE_DRIVE_FOLDER_ID`
- `GOOGLE_CREDENTIALS_JSON`

`GOOGLE_CREDENTIALS_JSON` should contain the full service account JSON content, not a file path.

## Google setup

1. Create a Google Cloud project.
2. Enable Google Sheets API and Google Drive API.
3. Create a service account.
4. Download the JSON key.
5. Share the target Google Sheet with the service account email.
6. Share the target Google Drive folder with the same service account email.

## Streamlit local run

```powershell
pip install -r requirements.txt
streamlit run app.py
```

## Push to GitHub

```powershell
git init
git add .
git commit -m "Initial SCI upload app"
```
