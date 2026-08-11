"""Public, privacy-conscious Streamlit demo for executive artifact synthesis."""

from __future__ import annotations

import hashlib
import os
from datetime import datetime

import streamlit as st

from database import add_document_to_db, initialize_chromadb
from document_processor import extract_text_from_file
from embeddings import chunk_text, extract_metadata_from_text
from export_summary import export_to_docx, export_to_pdf
from generation import generate_3x3_summary
from guardrails import (
    MAX_DOCUMENTS_PER_SESSION,
    MAX_UPLOAD_BYTES,
    UserFacingError,
    UsageState,
    get_secret,
    reserve_ai_call,
    reserve_document,
    validate_upload,
)
from retrieval import get_unique_metadata_values, retrieve_chunks


st.set_page_config(
    page_title="Executive Artifact Synthesizer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def env_flag(name: str, default: bool = False) -> bool:
    value = get_secret(name)
    if value is None:
        value = str(default)
    return str(value).lower() in {"1", "true", "yes", "on"}


def initialize_session() -> None:
    if "collection" not in st.session_state:
        st.session_state.collection = initialize_chromadb()
        st.session_state.usage = UsageState()
        st.session_state.processed_hashes = set()
        st.session_state.files = {}
        st.session_state.summaries = []


def reset_session() -> None:
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()


def friendly_failure(action: str, exc: Exception) -> None:
    if isinstance(exc, UserFacingError):
        st.warning(str(exc))
    else:
        st.error(f"{action} could not be completed. Please try again with a smaller document.")


initialize_session()
collection = st.session_state.collection
usage = st.session_state.usage
has_api_key = bool(get_secret("ANTHROPIC_API_KEY"))
ai_enabled = has_api_key and env_flag("ENABLE_AI", False)

st.title("Executive Artifact Synthesizer")
st.write("Turn project artifacts into concise, executive-ready wins, upcoming work, and risks.")
st.caption("Portfolio proof of concept · Uploaded content is isolated to this session and not intentionally retained.")

if ai_enabled:
    st.info("AI synthesis is enabled. Only upload content you are authorized to share with the AI provider.")
else:
    st.info("Safe demo mode is active. The workflow is fully interactive and uses no paid AI calls.")

upload_tab, summary_tab, history_tab = st.tabs(
    ["1 · Upload", "2 · Generate summary", "3 · Session results"]
)

with upload_tab:
    st.subheader("Upload a project artifact")
    st.write(
        f"Supported: PDF, Word, PowerPoint, Excel, and CSV · "
        f"{MAX_UPLOAD_BYTES // (1024 * 1024)} MB maximum · "
        f"{MAX_DOCUMENTS_PER_SESSION} documents per session"
    )
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "docx", "pptx", "xlsx", "csv"],
        accept_multiple_files=False,
    )

    if uploaded_file and st.button("Process document", type="primary"):
        try:
            validate_upload(uploaded_file)
            file_bytes = uploaded_file.getvalue()
            digest = hashlib.sha256(file_bytes).hexdigest()
            if digest in st.session_state.processed_hashes:
                raise UserFacingError("This document has already been processed in this session.")

            with st.spinner("Reading and organizing the document…"):
                text, file_type = extract_text_from_file(uploaded_file)
                if ai_enabled:
                    reserve_ai_call(usage)
                metadata = extract_metadata_from_text(text, use_ai=ai_enabled)
                metadata["artifact_type"] = file_type
                chunks = chunk_text(text)
                reserve_document(usage)
                add_document_to_db(collection, chunks, metadata, uploaded_file.name)

            st.session_state.processed_hashes.add(digest)
            st.session_state.files[uploaded_file.name] = {
                "metadata": metadata,
                "characters": len(text),
                "chunks": len(chunks),
            }
            st.success(f"Processed {uploaded_file.name}")
            left, right = st.columns(2)
            left.metric("Text characters", f"{len(text):,}")
            right.metric("Searchable sections", len(chunks))
            st.write(
                f"**Project:** {metadata['project']}  \n"
                f"**Team:** {metadata['team']}  \n"
                f"**Period:** {metadata['week']}"
            )
        except Exception as exc:
            friendly_failure("The document", exc)

with summary_tab:
    st.subheader("Generate a 3×3 executive summary")
    if collection.count() == 0:
        st.info("Upload at least one document to continue.")
    else:
        metadata_values = get_unique_metadata_values(collection)
        col1, col2 = st.columns(2)
        project = col1.selectbox("Project", ["All"] + metadata_values["projects"])
        team = col2.selectbox("Team", ["All"] + metadata_values["teams"])
        col3, col4 = st.columns(2)
        week = col3.selectbox("Week / period", ["All"] + metadata_values["weeks"])
        artifact_type = col4.selectbox("Artifact type", ["All"] + metadata_values["types"])
        filters = {
            "project": project,
            "team": team,
            "week": week,
            "artifact_type": artifact_type,
        }

        if st.button("Generate summary", type="primary", use_container_width=True):
            try:
                chunks = retrieve_chunks(collection, filters)
                if not chunks:
                    raise UserFacingError("No document sections match those filters.")
                if ai_enabled:
                    reserve_ai_call(usage)
                with st.spinner("Synthesizing the selected material…"):
                    summary = generate_3x3_summary(chunks, filters, use_ai=ai_enabled)
                documents = sorted({chunk["metadata"].get("file_name", "Unknown") for chunk in chunks})
                result = {
                    "timestamp": datetime.now(),
                    "summary": summary,
                    "filters": filters,
                    "documents": documents,
                    "num_chunks": len(chunks),
                    "mode": "AI" if ai_enabled else "Demo",
                }
                st.session_state.summaries.append(result)
                st.session_state.latest_summary = result
            except Exception as exc:
                friendly_failure("The summary", exc)

        if "latest_summary" in st.session_state:
            result = st.session_state.latest_summary
            summary = result["summary"]
            st.caption(
                f"{result['mode']} mode · {len(result['documents'])} document(s) · "
                f"{result['num_chunks']} sections"
            )
            win_col, upcoming_col, risk_col = st.columns(3)
            for column, title, items in (
                (win_col, "Wins", summary["wins"]),
                (upcoming_col, "Upcoming", summary["upcoming"]),
                (risk_col, "Risks", summary["risks"]),
            ):
                with column:
                    st.markdown(f"### {title}")
                    for index, item in enumerate(items, 1):
                        st.markdown(f"**{index}.** {item}")

            export_metadata = {
                "filters": result["filters"],
                "documents": result["documents"],
            }
            docx_path = export_to_docx(summary, export_metadata)
            pdf_path = export_to_pdf(summary, export_metadata)
            with open(docx_path, "rb") as docx_file:
                docx_data = docx_file.read()
            with open(pdf_path, "rb") as pdf_file:
                pdf_data = pdf_file.read()
            download_left, download_right = st.columns(2)
            download_left.download_button(
                "Download Word document",
                docx_data,
                "executive_summary.docx",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )
            download_right.download_button(
                "Download PDF",
                pdf_data,
                "executive_summary.pdf",
                "application/pdf",
                use_container_width=True,
            )

with history_tab:
    st.subheader("This session")
    st.write(f"Documents processed: **{usage.documents} / {MAX_DOCUMENTS_PER_SESSION}**")
    st.write(f"Summaries generated: **{len(st.session_state.summaries)}**")
    st.write("Nothing here is designed to persist after the session ends.")
    for index, result in enumerate(reversed(st.session_state.summaries), 1):
        with st.expander(f"Summary {len(st.session_state.summaries) - index + 1} · {result['timestamp']:%H:%M:%S}"):
            for section in ("wins", "upcoming", "risks"):
                st.markdown(f"**{section.title()}**")
                for item in result["summary"][section]:
                    st.write(f"- {item}")

with st.sidebar:
    st.header("Privacy & limits")
    st.write("Uploads are held in isolated, temporary memory for this browser session.")
    st.write("Do not upload confidential, personal, export-controlled, or regulated information.")
    st.write("The demo limits file size, document count, extracted text, and AI requests.")
    if st.button("Clear my session", use_container_width=True):
        reset_session()
    st.divider()
    st.caption("Built with Streamlit and optional Claude AI")
