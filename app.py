from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st

from app.config import load_config
from app.extractor import HEADERS, extract_pdf
from app.google_clients import append_row, build_credentials, upload_pdf


st.set_page_config(page_title="SCI PDF Uploader", layout="wide")


def save_temp_pdf(uploaded_file) -> Path:
    suffix = Path(uploaded_file.name).suffix or ".pdf"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.getvalue())
        return Path(tmp.name)


def main() -> None:
    config = load_config()
    st.title("SCI PDF Uploader")
    st.write("Upload SCI-02 or SCI-57 PDFs, extract the core fields, save the PDF to Google Drive, and append one row to Google Sheets.")

    with st.expander("Configuration", expanded=False):
        st.write("Set these environment variables in your deployment platform or local shell:")
        st.code(
            "GOOGLE_SHEET_ID\nGOOGLE_DRIVE_FOLDER_ID\nGOOGLE_CREDENTIALS_JSON",
            language="text",
        )
        st.write("`GOOGLE_CREDENTIALS_JSON` should contain the full service account JSON as a single environment variable.")

    if not config.spreadsheet_id or not config.drive_folder_id or not config.google_credentials_json:
        st.warning("Google configuration is missing. Add the environment variables before using upload.")
        return

    uploaded_file = st.file_uploader("Choose a PDF", type=["pdf"])
    worksheet_name = st.text_input("Worksheet name", value="raw_combined")

    if uploaded_file and st.button("Process PDF", type="primary"):
        temp_pdf = save_temp_pdf(uploaded_file)
        try:
            result = extract_pdf(temp_pdf)
            credentials = build_credentials(config.google_credentials_json)
            drive_link = upload_pdf(credentials, config.drive_folder_id, uploaded_file.name, uploaded_file.getvalue())
            row = dict(result.row)
            if drive_link:
                row["source_file"] = drive_link
            append_row(credentials, config.spreadsheet_id, worksheet_name, HEADERS, row)

            st.success("PDF processed and saved.")
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Extracted Data")
                st.json(row)
            with col2:
                st.subheader("Summary")
                st.metric("Confidence", result.confidence)
                st.write(f"Drive link: {drive_link or 'Uploaded without returned link'}")
                st.write(f"Form type: {row.get('form_type', '')}")
                st.write(f"Scan number: {row.get('scan_number', '')}")
        except Exception as exc:
            st.error(f"Processing failed: {exc}")
        finally:
            temp_pdf.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
