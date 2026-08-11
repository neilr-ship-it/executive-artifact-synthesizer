"""Runtime limits and secret loading for the public demo."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass


ALLOWED_EXTENSIONS = {"pdf", "docx", "pptx", "xlsx", "csv"}
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_MB", "5")) * 1024 * 1024
MAX_EXTRACTED_CHARACTERS = int(os.getenv("MAX_EXTRACTED_CHARACTERS", "50000"))
MAX_DOCUMENTS_PER_SESSION = int(os.getenv("MAX_DOCUMENTS_PER_SESSION", "3"))
MAX_AI_CALLS_PER_SESSION = int(os.getenv("MAX_AI_CALLS_PER_SESSION", "4"))
MIN_SECONDS_BETWEEN_AI_CALLS = float(os.getenv("MIN_SECONDS_BETWEEN_AI_CALLS", "3"))


class UserFacingError(Exception):
    """An expected error that is safe to display to a visitor."""


@dataclass
class UsageState:
    documents: int = 0
    ai_calls: int = 0
    last_ai_call_at: float = 0.0


def get_secret(name: str) -> str | None:
    """Read a secret from Streamlit Cloud or the local environment."""
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st

        return st.secrets.get(name)
    except Exception:
        return None


def validate_upload(uploaded_file) -> None:
    extension = uploaded_file.name.rsplit(".", 1)[-1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise UserFacingError("That file type is not supported.")
    if uploaded_file.size > MAX_UPLOAD_BYTES:
        max_mb = MAX_UPLOAD_BYTES // (1024 * 1024)
        raise UserFacingError(f"Please upload a file smaller than {max_mb} MB.")


def reserve_document(usage: UsageState) -> None:
    if usage.documents >= MAX_DOCUMENTS_PER_SESSION:
        raise UserFacingError(
            f"This public demo accepts up to {MAX_DOCUMENTS_PER_SESSION} documents per session."
        )
    usage.documents += 1


def reserve_ai_call(usage: UsageState) -> None:
    now = time.monotonic()
    if usage.ai_calls >= MAX_AI_CALLS_PER_SESSION:
        raise UserFacingError(
            "This session has reached the AI usage limit. Refresh later or use demo mode."
        )
    if usage.last_ai_call_at and now - usage.last_ai_call_at < MIN_SECONDS_BETWEEN_AI_CALLS:
        raise UserFacingError("Please wait a few seconds before making another AI request.")
    usage.ai_calls += 1
    usage.last_ai_call_at = now
