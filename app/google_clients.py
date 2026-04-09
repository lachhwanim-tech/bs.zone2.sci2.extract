from __future__ import annotations

import json
from io import BytesIO
from typing import Iterable

import gspread
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload


SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def build_credentials(credentials_json: str) -> Credentials:
    info = json.loads(credentials_json)
    return Credentials.from_service_account_info(info, scopes=SCOPES)


def build_sheets_client(credentials: Credentials) -> gspread.Client:
    return gspread.authorize(credentials)


def build_drive_service(credentials: Credentials):
    return build("drive", "v3", credentials=credentials)


def append_row(credentials: Credentials, spreadsheet_id: str, worksheet_name: str, headers: list[str], row: dict[str, str]) -> None:
    client = build_sheets_client(credentials)
    spreadsheet = client.open_by_key(spreadsheet_id)
    try:
        worksheet = spreadsheet.worksheet(worksheet_name)
    except gspread.WorksheetNotFound:
        worksheet = spreadsheet.add_worksheet(title=worksheet_name, rows=1000, cols=max(len(headers), 26))
        worksheet.append_row(headers)
    existing_headers = worksheet.row_values(1)
    if existing_headers != headers:
        worksheet.clear()
        worksheet.append_row(headers)
    worksheet.append_row([row.get(header, "") for header in headers], value_input_option="USER_ENTERED")


def upload_pdf(credentials: Credentials, folder_id: str, file_name: str, pdf_bytes: bytes) -> str:
    drive = build_drive_service(credentials)
    media = MediaIoBaseUpload(BytesIO(pdf_bytes), mimetype="application/pdf", resumable=False)
    metadata = {"name": file_name, "parents": [folder_id]}
    created = drive.files().create(body=metadata, media_body=media, fields="id, webViewLink").execute()
    return created.get("webViewLink", "")
