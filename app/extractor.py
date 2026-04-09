from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from pypdf import PdfReader


HEADERS = [
    "source_file",
    "form_type",
    "scan_number",
    "beas_file_no",
    "reference_no",
    "form_date",
    "satsang_place",
    "attached_to",
    "area",
    "title",
    "first_name",
    "last_name",
    "date_of_birth",
    "age",
    "father_or_husband_name",
    "address",
    "pin",
    "telephone_no",
    "date_of_initiation",
    "place_of_initiation",
    "educational_qualifications",
    "profession_occupation",
    "service_details",
    "annual_income",
    "approx_time_available_daily",
    "conveyance_held",
    "doing_sewa_in_beas",
    "beas_department",
    "beas_period_from",
    "beas_period_to",
    "doing_sewa_at_centre",
    "kind_of_sewa",
    "since_when",
    "child_1_name",
    "child_1_age",
    "child_1_marital_status",
    "child_2_name",
    "child_2_age",
    "child_2_marital_status",
    "child_3_name",
    "child_3_age",
    "child_3_marital_status",
    "other_details",
    "aadhaar_number",
    "has_uid_copy",
    "has_photo",
    "applicant_signature_present",
    "countersigned_by_area_secretary",
    "extraction_confidence",
    "review_status",
]


@dataclass
class ExtractionResult:
    row: Dict[str, str]
    confidence: float
    text: str


def default_row() -> Dict[str, str]:
    return {header: "" for header in HEADERS}


def normalize_text(text: str) -> str:
    text = text.replace("\x0c", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def read_pdf_text(pdf_path: Path) -> str:
    chunks: List[str] = []
    reader = PdfReader(str(pdf_path))
    for page in reader.pages:
        chunks.append(page.extract_text() or "")
    return normalize_text("\n".join(chunks))


def extract_first(pattern: str, text: str, flags: int = re.IGNORECASE) -> str:
    match = re.search(pattern, text, flags)
    if not match:
        return ""
    return " ".join(group.strip() for group in match.groups() if group is not None).strip()


def detect_form_type(text: str) -> str:
    upper_text = text.upper()
    if "PROPOSAL FOR APPROVAL OF SATSANG READER" in upper_text or "SCI/2010/57" in upper_text:
        return "SCI-57"
    return "SCI-02"


def extract_name_parts(text: str) -> Dict[str, str]:
    result = {"title": "", "first_name": "", "last_name": ""}
    match = re.search(
        r"\((?:Mr\./Mrs\./Ms\.|MR\./MRS\./MS\.)\)\s*[:\-]?\s*([A-Za-z.]+)?\s*([A-Za-z][A-Za-z\s'-]+?)\s*-\s*([A-Za-z][A-Za-z\s'-]+)",
        text,
        re.IGNORECASE,
    )
    if match:
        result["title"] = collapse_value(match.group(1) or "")
        result["first_name"] = collapse_value(match.group(2))
        result["last_name"] = collapse_value(match.group(3))
    return result


def parse_yes_no_near(label: str, text: str) -> str:
    value = extract_first(rf"{label}.*?(YES|NO)", text)
    return value.title() if value else ""


def extract_aadhaar(text: str) -> str:
    match = re.search(r"\b(\d{4}\s?\d{4}\s?\d{4})\b", text)
    if not match:
        return ""
    return re.sub(r"\s+", "", match.group(1))


def extract_scan_number(text: str, source_name: str) -> str:
    candidates = [
        extract_first(r"\b(I[-/]?\d{6,}[-/A-Z0-9]*)\b", text),
        extract_first(r"\b([A-Z]-\d{6,}[-/A-Z0-9]*)\b", text),
        extract_first(r"\b(SCI/\d{4}/\d+)\b", text),
    ]
    for candidate in candidates:
        if candidate:
            return candidate
    return Path(source_name).stem


def collapse_value(value: str) -> str:
    value = re.sub(r"\s+", " ", value or "")
    return value.strip(" -:_")


def score_row(row: Dict[str, str]) -> float:
    key_fields = [
        "first_name",
        "date_of_birth",
        "father_or_husband_name",
        "address",
        "date_of_initiation",
    ]
    filled = sum(1 for field in key_fields if row.get(field))
    return round(filled / len(key_fields), 2)


def map_common_fields(text: str, source_name: str) -> Dict[str, str]:
    row = default_row()
    row["source_file"] = source_name
    row["form_type"] = detect_form_type(text)
    row.update(extract_name_parts(text))

    row["scan_number"] = extract_scan_number(text, source_name)
    row["beas_file_no"] = extract_first(r"BEAS FILE NO\.?\s*[:\-]?\s*([A-Z0-9/.-]+)", text)
    row["reference_no"] = extract_first(r"(?:^|\n)NO\.?\s*[:\-]?\s*([A-Z0-9/.-]+)", text)
    row["form_date"] = extract_first(r"DATE\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", text)
    row["satsang_place"] = extract_first(r"NAME OF SATSANG PLACE\s*[:\-]?\s*(.+?)(?:ATTACHED TO|AREA\s*:)", text)
    row["attached_to"] = extract_first(r"ATTACHED TO\s*[:\-]?\s*(.+?)(?:AREA\s*:|$)", text)
    row["area"] = extract_first(r"AREA\s*[:\-]?\s*(.+?)(?:\n|1\.)", text)
    row["date_of_birth"] = extract_first(r"DATE OF BIRTH\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", text)
    row["age"] = extract_first(r"AGE\s*[:\-]?\s*([0-9]{1,3})", text)
    row["father_or_husband_name"] = extract_first(
        r"FATHER'?S/? HUSBAND'?S NAME\s*[:\-]?\s*(?:SHRI\s+)?(.+?)(?:\n|ADDRESS|COMPLETE POSTAL ADDRESS)",
        text,
    )
    row["address"] = extract_first(
        r"(?:ADDRESS|COMPLETE POSTAL ADDRESS)\s*[:\-]?\s*(.+?)(?:PIN\s*:|TELEPHONE NO|DATE OF INITIATION)",
        text,
    )
    row["pin"] = extract_first(r"\bPIN\s*[:\-]?\s*([0-9]{6})", text)
    row["telephone_no"] = extract_first(r"TELEPHONE NO\.?\s*[:\-]?\s*([0-9+\- ]{8,20})", text)
    row["date_of_initiation"] = extract_first(
        r"DATE OF INITIATION(?: \(NAAM DAAN\))?\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        text,
    )
    row["place_of_initiation"] = extract_first(r"PLACE OF INITIATION\s*[:\-]?\s*(.+?)(?:\n|ANNUAL INCOME|EDUCATIONAL)", text)
    row["educational_qualifications"] = extract_first(
        r"EDUCATIONAL QUALIFICATIONS\s*[:\-]?\s*(.+?)(?:\n|PROFESSION|DATE OF INITIATION|ANNUAL INCOME)",
        text,
    )
    row["profession_occupation"] = extract_first(
        r"(?:PROFESSION / OCCUPATION|PROFESSION)\s*[:\-]?\s*(.+?)(?:\n|\(GIVE DETAILS OF SERVICE\)|EDUCATIONAL QUALIFICATIONS|ANNUAL INCOME)",
        text,
    )
    row["service_details"] = extract_first(r"GIVE DETAILS OF SERVICE\s*\)?\s*(.+?)(?:\n|ANNUAL INCOME)", text)
    row["annual_income"] = extract_first(r"ANNUAL INCOME\s*[:\-]?\s*(.+?)(?:\n|APPROXIMATE TIME AVAILABLE|ARE YOU DOING SEWA)", text)
    row["approx_time_available_daily"] = extract_first(
        r"APPROXIMATE TIME AVAILABLE FOR SEWA DUTY DAILY\s*[:\-]?\s*(.+?)(?:\n|CONVEYANCE HELD|ARE YOU DOING SEWA)",
        text,
    )
    row["conveyance_held"] = extract_first(r"CONVEYANCE HELD\s*[:\-]?\s*(.+?)(?:\n|ARE YOU DOING SEWA)", text)
    row["doing_sewa_in_beas"] = parse_yes_no_near("ARE YOU DOING SEWA IN BEAS", text)
    row["beas_department"] = extract_first(
        r"IF SO, STATE DEPARTMENT\s*[:\-]?\s*(.+?)\s+PERIOD\s*[-–]\s*FROM",
        text,
    )
    row["beas_period_from"] = extract_first(r"PERIOD\s*[-–]\s*FROM\s*[:\-]?\s*(.+?)\s+TO\s*[:\-]?", text)
    row["beas_period_to"] = extract_first(r"\bTO\s*[:\-]?\s*(.+?)(?:\n|ARE YOU DOING SEWA AT CENTRE)", text)
    row["doing_sewa_at_centre"] = parse_yes_no_near("ARE YOU DOING SEWA AT CENTRE", text)
    if not row["doing_sewa_at_centre"]:
        row["doing_sewa_at_centre"] = parse_yes_no_near("ARE YOU DOING SEWA AT PRESENT", text)
    row["kind_of_sewa"] = extract_first(
        r"(?:IF SO, STATE KIND OF SEWA|IF SO, NATURE OF SEWA)\s*[:\-]?\s*(.+?)(?:\n|SINCE WHEN|PLACE FO SEWA|PLACE FOR SEWA)",
        text,
    )
    row["since_when"] = extract_first(r"SINCE WHEN\s*[:\-]?\s*(.+?)(?:\n|DETAILS OF CHILDREN|MENTION SHABD)", text)
    row["other_details"] = extract_first(
        r"(?:ANY OTHER DETAILS|CHARACTER)\s*[:\-]?\s*(.+?)(?:\n|SIGNATURE OF APPLICANT|SECRETARY/AREA SECRETARY)",
        text,
    )
    row["aadhaar_number"] = extract_aadhaar(text)
    row["has_uid_copy"] = "Yes" if row["aadhaar_number"] else ""
    row["has_photo"] = "Yes" if "PHOTO" in text.upper() or "PHOTOGRAPH" in text.upper() else ""
    row["applicant_signature_present"] = "Yes" if "SIGNATURE OF APPLICANT" in text.upper() else ""
    row["countersigned_by_area_secretary"] = (
        "Yes" if "COUNTERSIGNED BY AREA SECRETARY" in text.upper() or "SECRETARY/AREA SECRETARY" in text.upper() else ""
    )
    return {key: collapse_value(value) for key, value in row.items()}


def extract_pdf(pdf_path: Path) -> ExtractionResult:
    text = read_pdf_text(pdf_path)
    row = map_common_fields(text, pdf_path.name)
    confidence = score_row(row)
    row["extraction_confidence"] = str(confidence)
    row["review_status"] = "Pending" if confidence >= 0.6 else "Doubtful"
    return ExtractionResult(row=row, confidence=confidence, text=text)
