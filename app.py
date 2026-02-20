import streamlit as st
from document_processor import extract_text_from_file
from embeddings import chunk_text, extract_metadata_from_text
from database import initialize_chromadb, add_document_to_db
import time

st.title("Simple RAG System")
st.write("Upload project artifacts to generate executive summaries")

# Initialize database
collection = initialize_chromadb()

uploaded_file = st.file_uploader(
    "Upload an artifact",
    type=['pdf', 'docx', 'pptx', 'xlsx', 'csv']
)

if uploaded_file:
    # Progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Step 1: Extract text
    status_text.text("📄 Extracting text from file...")
    progress_bar.progress(20)
    text, file_type = extract_text_from_file(uploaded_file)
    time.sleep(0.3)
    
    # Step 2: Extract metadata with Claude
    status_text.text("🤖 Extracting metadata with AI...")
    progress_bar.progress(40)
    metadata = extract_metadata_from_text(text)
    metadata['artifact_type'] = file_type  # Override with actual file type
    time.sleep(0.3)
    
    # Step 3: Chunk text
    status_text.text("✂️ Splitting text into chunks...")
    progress_bar.progress(60)
    chunks = chunk_text(text)
    time.sleep(0.3)
    
    # Step 4: Store in database
    status_text.text(f"💾 Storing {len(chunks)} chunks in database...")
    progress_bar.progress(80)
    
    num_chunks = add_document_to_db(
        collection, 
        chunks, 
        metadata, 
        uploaded_file.name
    )
    
    # Complete
    progress_bar.progress(100)
    status_text.text("✅ Processing complete!")
    time.sleep(0.5)
    
    # Clear progress indicators
    progress_bar.empty()
    status_text.empty()
    
    # Display results
    st.success(f"✅ Successfully stored {uploaded_file.name} in database!")
    
    # Show extracted metadata
    st.subheader("📋 Extracted Metadata:")
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Project:** {metadata['project']}")
        st.write(f"**Team:** {metadata['team']}")
    with col2:
        st.write(f"**Week:** {metadata['week']}")
        st.write(f"**Type:** {metadata['artifact_type']}")
    
    # Stats
    st.subheader("📊 Storage Stats:")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Characters", len(text))
        st.metric("Chunks Stored", num_chunks)
    with col2:
        st.metric("Database Size", collection.count())
    
    # Show chunks
    with st.expander("View Document Chunks"):
        for i, chunk in enumerate(chunks):
            st.text_area(f"Chunk {i+1}", chunk, height=100)