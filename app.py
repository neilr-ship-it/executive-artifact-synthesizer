import streamlit as st
import PyPDF2
from docx import Document
import io

st.title("Simple RAG System")
st.write("Upload project artifacts to generate executive summaries")

uploaded_file = st.file_uploader(
    "Upload an artifact (PDF or DOCX)",
    type=['pdf', 'docx']
)

if uploaded_file:
    if uploaded_file.name.endswith('.pdf'):
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
    
    elif uploaded_file.name.endswith('.docx'):
        doc = Document(uploaded_file)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
    
    st.success(f"Successfully extracted text from {uploaded_file.name}")
    st.subheader("Extracted Text:")
    st.text_area("Content", text, height=300)
    
    st.write(f"**File name:** {uploaded_file.name}")
    st.write(f"**Characters extracted:** {len(text)}")