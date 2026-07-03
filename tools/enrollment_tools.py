"""Enrollment tools backed by mock data."""

from typing import Any

from tools.mock_data import APPLICANTS, DEADLINES, PROGRAMS


def _normalize_program_name(program_name: str) -> str | None:
    """Match a user-provided program name to a known program key."""
    normalized = program_name.strip().lower()

    if normalized in PROGRAMS:
        return normalized

    aliases = {
        "computer science": "bs computer science",
        "bs cs": "bs computer science",
        "bachelor of science in computer science": "bs computer science",
        "data science": "ms data science",
        "ms ds": "ms data science",
        "mba": "mba business administration",
        "business administration": "mba business administration",
    }
    if normalized in aliases:
        return aliases[normalized]

    for key in PROGRAMS:
        if key in normalized or normalized in key:
            return key

    return None


def get_program_info(program_name: str) -> dict[str, Any]:
    """
    Return program details including duration, tuition, and prerequisites.

    Args:
        program_name: Name or partial name of the academic program.

    Returns:
        Dict with program name, duration, tuition, and prerequisites.
    """
    key = _normalize_program_name(program_name)
    if key is None:
        return {
            "error": f"No program found matching '{program_name}'.",
            "available_programs": [p["program_name"] for p in PROGRAMS.values()],
        }
    return dict(PROGRAMS[key])


def check_application_status(applicant_id: str) -> dict[str, Any]:
    """
    Return application status for a given applicant ID.

    Args:
        applicant_id: Applicant identifier (e.g., APP-1042).

    Returns:
        Dict with applicant name, program, status, and next step.
    """
    applicant_id = applicant_id.strip().upper()
    if applicant_id not in APPLICANTS:
        return {
            "error": f"No application found for ID '{applicant_id}'.",
            "hint": "Please verify your applicant ID and try again.",
        }

    record = dict(APPLICANTS[applicant_id])
    if record.get("pending_documents"):
        record["documents_still_needed"] = record.pop("pending_documents")
    return record


def get_deadlines(program_name: str) -> dict[str, Any]:
    """
    Return key deadlines for a program.

    Args:
        program_name: Name or partial name of the academic program.

    Returns:
        Dict with application, document, and decision notification deadlines.
    """
    key = _normalize_program_name(program_name)
    if key is None:
        return {
            "error": f"No deadlines found for program '{program_name}'.",
            "available_programs": [d["program_name"] for d in DEADLINES.values()],
        }
    return dict(DEADLINES[key])
