import streamlit as st
from document_processor import extract_text_from_file
from embeddings import chunk_text, extract_metadata_from_text
from database import initialize_chromadb, add_document_to_db
from retrieval import get_unique_metadata_values, retrieve_chunks
from generation import generate_3x3_summary
from export_summary import export_to_docx, export_to_pdf
import time
from datetime import datetime
import json
import os

st.set_page_config(page_title="Microsoft RAG System", page_icon="📊", layout="wide")

st.title("Microsoft Executive Summary Generator")
st.write("Automated synthesis of project artifacts into executive-ready 3x3 summaries")

# Initialize database
collection = initialize_chromadb()

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs(["Upload Documents", "Generate Summary", "Summary History", "Upload History"])

# ========== TAB 1: UPLOAD ==========
with tab1:
    st.header("Upload Project Artifacts")
    
    uploaded_file = st.file_uploader(
        "Upload an artifact",
        type=['pdf', 'docx', 'pptx', 'xlsx', 'csv']
    )
    
    if uploaded_file:
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Step 1: Extract text
        status_text.text("Extracting text from file...")
        progress_bar.progress(20)
        text, file_type = extract_text_from_file(uploaded_file)
        time.sleep(0.3)
        
        # Step 2: Extract metadata
        status_text.text("Extracting metadata with AI...")
        progress_bar.progress(40)
        metadata = extract_metadata_from_text(text)
        metadata['artifact_type'] = file_type
        time.sleep(0.3)
        
        # Step 3: Chunk text
        status_text.text("Splitting text into chunks...")
        progress_bar.progress(60)
        chunks = chunk_text(text)
        time.sleep(0.3)
        
        # Step 4: Store in database
        status_text.text(f"Storing {len(chunks)} chunks in database...")
        progress_bar.progress(80)
        
        num_chunks = add_document_to_db(
            collection, 
            chunks, 
            metadata, 
            uploaded_file.name
        )
        
        # Complete
        progress_bar.progress(100)
        status_text.text("Processing complete!")
        time.sleep(0.5)
        
        # Clear progress indicators
        progress_bar.empty()
        status_text.empty()
        
        # Log the upload
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "filename": uploaded_file.name,
            "project": metadata['project'],
            "team": metadata['team'],
            "week": metadata['week'],
            "type": metadata['artifact_type'],
            "chunks": num_chunks,
            "characters": len(text)
        }
        
        # Append to log file
        log_file = "upload_history.jsonl"
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
        
        # Display results
        st.success(f"Successfully stored {uploaded_file.name} in database!")
        
        # Show extracted metadata
        st.subheader("Extracted Metadata:")
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Project:** {metadata['project']}")
            st.write(f"**Team:** {metadata['team']}")
        with col2:
            st.write(f"**Week:** {metadata['week']}")
            st.write(f"**Type:** {metadata['artifact_type']}")
        
        # Stats
        st.subheader("Storage Stats:")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Characters", len(text))
            st.metric("Chunks Stored", num_chunks)
        with col2:
            st.metric("Database Size", collection.count())

# ========== TAB 2: SEARCH & GENERATE ==========
with tab2:
    st.header("Generate Executive Summary")
    
    # Get unique values for filters
    metadata_values = get_unique_metadata_values(collection)
    
    if collection.count() == 0:
        st.info("No documents in database. Upload documents in the 'Upload Documents' tab first.")
    else:
        st.subheader("Select Filters")
        
        # Create filter dropdowns
        col1, col2 = st.columns(2)
        
        with col1:
            project = st.selectbox(
                "Project",
                ["All"] + metadata_values['projects']
            )
            
            team = st.selectbox(
                "Team",
                ["All"] + metadata_values['teams']
            )
        
        with col2:
            week = st.selectbox(
                "Week/Period",
                ["All"] + metadata_values['weeks']
            )
            
            artifact_type = st.selectbox(
                "Artifact Type",
                ["All"] + metadata_values['types']
            )
        
        # Search button
        if st.button("Search Documents", type="primary", use_container_width=True):
            filters = {
                'project': project,
                'team': team,
                'week': week,
                'artifact_type': artifact_type
            }
            
            with st.spinner("Retrieving relevant documents..."):
                chunks = retrieve_chunks(collection, filters)
            
            # Store in session state
            st.session_state['all_chunks'] = chunks
            st.session_state['filters'] = filters
            
            if not chunks:
                st.warning("No documents match your filters. Try adjusting your search criteria.")
            else:
                # Group chunks by file
                files = {}
                for chunk in chunks:
                    file_name = chunk['metadata'].get('file_name', 'Unknown')
                    if file_name not in files:
                        files[file_name] = {
                            'chunks': [],
                            'metadata': chunk['metadata']
                        }
                    files[file_name]['chunks'].append(chunk)
                
                st.session_state['files'] = files
                
                st.success(f"Found {len(chunks)} chunks from {len(files)} documents")
                
                # Display retrieved documents
                st.subheader("Retrieved Documents")
                
                for file_name, file_data in files.items():
                    with st.expander(f"{file_name} ({len(file_data['chunks'])} chunks)"):
                        st.write(f"**Project:** {file_data['metadata'].get('project', 'Unknown')}")
                        st.write(f"**Team:** {file_data['metadata'].get('team', 'Unknown')}")
                        st.write(f"**Week:** {file_data['metadata'].get('week', 'Unknown')}")
                        st.divider()
                        
                        for i, chunk in enumerate(file_data['chunks']):
                            st.text_area(
                                f"Chunk {chunk['metadata'].get('chunk_index', i)}",
                                chunk['text'],
                                height=150,
                                key=f"{file_name}_{i}"
                            )
        
        # Document selection for summary generation
        if 'files' in st.session_state and st.session_state['files']:
            st.divider()
            st.subheader("Select Documents for Summary")
            
            # Create checkboxes for each file
            selected_files = []
            
            for file_name in st.session_state['files'].keys():
                if st.checkbox(file_name, value=True, key=f"select_{file_name}"):
                    selected_files.append(file_name)
            
            # Generate summary button
            if st.button("Generate 3x3 Summary", type="primary", use_container_width=True):
                if not selected_files:
                    st.warning("Please select at least one document to generate a summary.")
                else:
                    # Filter chunks to only selected files
                    selected_chunks = []
                    for file_name in selected_files:
                        selected_chunks.extend(st.session_state['files'][file_name]['chunks'])
                    
                    with st.spinner("Generating executive summary with AI..."):
                        summary = generate_3x3_summary(selected_chunks, st.session_state['filters'])
                    
                    if summary:
                        st.success("Summary generated successfully!")
                        
                        # Log the summary generation
                        summary_log_entry = {
                            "timestamp": datetime.now().isoformat(),
                            "documents": selected_files,
                            "num_documents": len(selected_files),
                            "num_chunks": len(selected_chunks),
                            "filters": st.session_state['filters'],
                            "summary": summary
                        }
                        
                        summary_log_file = "summary_history.jsonl"
                        with open(summary_log_file, 'a') as f:
                            f.write(json.dumps(summary_log_entry) + '\n')
                        
                        st.divider()
                        st.subheader("3x3 Executive Summary")
                        
                        st.caption(f"Based on {len(selected_files)} document(s): {', '.join(selected_files)}")
                        
                        # Display in columns
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.markdown("### Wins")
                            for i, win in enumerate(summary['wins'], 1):
                                st.markdown(f"**{i}.** {win}")
                        
                        with col2:
                            st.markdown("### Upcoming")
                            for i, item in enumerate(summary['upcoming'], 1):
                                st.markdown(f"**{i}.** {item}")
                        
                        with col3:
                            st.markdown("### Risks")
                            for i, risk in enumerate(summary['risks'], 1):
                                st.markdown(f"**{i}.** {risk}")
                        
                        # Export buttons
                        st.divider()
                        st.subheader("Export Summary")
                        
                        col1, col2 = st.columns(2)
                        
                        export_metadata = {
                            'filters': st.session_state['filters'],
                            'documents': selected_files,
                            'num_documents': len(selected_files),
                            'num_chunks': len(selected_chunks)
                        }
                        
                        with col1:
                            if st.button("Export to Word (.docx)", use_container_width=True):
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                filename = f"3x3_summary_{timestamp}.docx"
                                filepath = export_to_docx(summary, export_metadata, filename)
                                
                                with open(filepath, 'rb') as f:
                                    st.download_button(
                                        label="Download Word Document",
                                        data=f,
                                        file_name=filename,
                                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                        use_container_width=True
                                    )
                        
                        with col2:
                            if st.button("Export to PDF", use_container_width=True):
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                filename = f"3x3_summary_{timestamp}.pdf"
                                filepath = export_to_pdf(summary, export_metadata, filename)
                                
                                with open(filepath, 'rb') as f:
                                    st.download_button(
                                        label="Download PDF",
                                        data=f,
                                        file_name=filename,
                                        mime="application/pdf",
                                        use_container_width=True
                                    )

# ========== TAB 3: SUMMARY HISTORY ==========
with tab3:
    st.header("Summary History")
    
    summary_log_file = "summary_history.jsonl"
    
    if not os.path.exists(summary_log_file):
        st.info("No summary history yet. Generate summaries to see history here.")
    else:
        # Read log file
        entries = []
        with open(summary_log_file, 'r') as f:
            for line in f:
                try:
                    entries.append(json.loads(line))
                except:
                    pass
        
        if entries:
            st.write(f"Total summaries generated: {len(entries)}")
            
            # Display summaries
            st.subheader("Generated Summaries")
            
            for idx, entry in enumerate(reversed(entries), 1):
                timestamp = datetime.fromisoformat(entry['timestamp']).strftime("%Y-%m-%d %H:%M:%S")
                
                # Create summary title
                filters_str = []
                if entry['filters'].get('project') and entry['filters']['project'] != "All":
                    filters_str.append(f"Project: {entry['filters']['project']}")
                if entry['filters'].get('team') and entry['filters']['team'] != "All":
                    filters_str.append(f"Team: {entry['filters']['team']}")
                if entry['filters'].get('week') and entry['filters']['week'] != "All":
                    filters_str.append(f"Week: {entry['filters']['week']}")
                
                filter_display = ", ".join(filters_str) if filters_str else "All documents"
                
                with st.expander(f"Summary #{len(entries) - idx + 1} - {timestamp} - {filter_display}"):
                    # Show metadata
                    st.write(f"**Generated:** {timestamp}")
                    st.write(f"**Documents Used:** {entry['num_documents']}")
                    st.write(f"**Chunks Processed:** {entry['num_chunks']}")
                    
                    # Show filters applied
                    st.write("**Filters Applied:**")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"- Project: {entry['filters'].get('project', 'All')}")
                        st.write(f"- Team: {entry['filters'].get('team', 'All')}")
                    with col2:
                        st.write(f"- Week: {entry['filters'].get('week', 'All')}")
                        st.write(f"- Type: {entry['filters'].get('artifact_type', 'All')}")
                    
                    # Show source documents
                    st.write("**Source Documents:**")
                    for doc in entry['documents']:
                        st.write(f"- {doc}")
                    
                    st.divider()
                    
                    # Show the actual summary
                    st.subheader("3x3 Executive Summary")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.markdown("### Wins")
                        for i, win in enumerate(entry['summary']['wins'], 1):
                            st.markdown(f"**{i}.** {win}")
                    
                    with col2:
                        st.markdown("### Upcoming")
                        for i, item in enumerate(entry['summary']['upcoming'], 1):
                            st.markdown(f"**{i}.** {item}")
                    
                    with col3:
                        st.markdown("### Risks")
                        for i, risk in enumerate(entry['summary']['risks'], 1):
                            st.markdown(f"**{i}.** {risk}")
                    
                    # Export buttons for historical summaries
                    st.divider()
                    st.subheader("Export This Summary")
                    
                    col1, col2 = st.columns(2)
                    
                    history_metadata = {
                        'filters': entry['filters'],
                        'documents': entry['documents'],
                        'num_documents': entry['num_documents'],
                        'num_chunks': entry['num_chunks']
                    }
                    
                    with col1:
                        if st.button(f"Export to Word (.docx)", key=f"export_docx_{idx}", use_container_width=True):
                            timestamp_str = datetime.fromisoformat(entry['timestamp']).strftime("%Y%m%d_%H%M%S")
                            filename = f"3x3_summary_{timestamp_str}.docx"
                            filepath = export_to_docx(entry['summary'], history_metadata, filename)
                            
                            with open(filepath, 'rb') as f:
                                st.download_button(
                                    label="Download Word Document",
                                    data=f,
                                    file_name=filename,
                                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                    key=f"download_docx_{idx}",
                                    use_container_width=True
                                )
                    
                    with col2:
                        if st.button(f"Export to PDF", key=f"export_pdf_{idx}", use_container_width=True):
                            timestamp_str = datetime.fromisoformat(entry['timestamp']).strftime("%Y%m%d_%H%M%S")
                            filename = f"3x3_summary_{timestamp_str}.pdf"
                            filepath = export_to_pdf(entry['summary'], history_metadata, filename)
                            
                            with open(filepath, 'rb') as f:
                                st.download_button(
                                    label="Download PDF",
                                    data=f,
                                    file_name=filename,
                                    mime="application/pdf",
                                    key=f"download_pdf_{idx}",
                                    use_container_width=True
                                )
            
            # Option to clear history
            st.divider()
            if st.button("Clear Summary History"):
                os.remove(summary_log_file)
                st.success("Summary history cleared!")
                st.rerun()
        else:
            st.info("No summary history yet.")

# ========== TAB 4: UPLOAD HISTORY ==========
with tab4:
    st.header("Upload History")
    
    log_file = "upload_history.jsonl"
    
    if not os.path.exists(log_file):
        st.info("No upload history yet. Upload documents to see history here.")
    else:
        # Read log file
        entries = []
        with open(log_file, 'r') as f:
            for line in f:
                try:
                    entries.append(json.loads(line))
                except:
                    pass
        
        if entries:
            st.write(f"Total uploads: {len(entries)}")
            
            # Display as table
            st.subheader("Recent Uploads")
            
            for entry in reversed(entries[-20:]):  # Show last 20
                timestamp = datetime.fromisoformat(entry['timestamp']).strftime("%Y-%m-%d %H:%M:%S")
                
                with st.expander(f"{entry['filename']} - {timestamp}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Project:** {entry['project']}")
                        st.write(f"**Team:** {entry['team']}")
                        st.write(f"**Week:** {entry['week']}")
                    with col2:
                        st.write(f"**Type:** {entry['type']}")
                        st.write(f"**Chunks:** {entry['chunks']}")
                        st.write(f"**Characters:** {entry['characters']}")
            
            # Option to clear history
            st.divider()
            if st.button("Clear Upload History"):
                os.remove(log_file)
                st.success("Upload history cleared!")
                st.rerun()
        else:
            st.info("No upload history yet.")

# ========== SIDEBAR: DATABASE STATS ==========
with st.sidebar:
    st.header("Database Stats")
    st.metric("Total Documents", collection.count())
    st.metric("Unique Projects", len(metadata_values['projects']))
    st.metric("Unique Teams", len(metadata_values['teams']))
    
    st.divider()
    
    st.header("About")
    st.write("This system automates the synthesis gap by:")
    st.write("- Auto-tagging uploaded documents")
    st.write("- Retrieving relevant information")
    st.write("- Generating executive summaries")
    
    st.divider()
    
    st.caption("Built with Streamlit, ChromaDB, and Claude AI")