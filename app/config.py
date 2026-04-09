from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class AppConfig:
    spreadsheet_id: str
    drive_folder_id: str
    google_credentials_json: str


def load_config() -> AppConfig:
    return AppConfig(
        spreadsheet_id=os.getenv("GOOGLE_SHEET_ID", "").strip(),
        drive_folder_id=os.getenv("GOOGLE_DRIVE_FOLDER_ID", "").strip(),
        google_credentials_json=os.getenv("GOOGLE_CREDENTIALS_JSON", "").strip(),
    )
