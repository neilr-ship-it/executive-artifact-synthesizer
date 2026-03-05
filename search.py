import streamlit as st
from database import initialize_chromadb
from retrieval import get_unique_metadata_values, retrieve_chunks
from generation import generate_3x3_summary

st.title("Search & Retrieve Documents")
st.write("Filter documents by metadata to find relevant information")

# Initialize database
collection = initialize_chromadb()

# Get unique values for filters
metadata_values = get_unique_metadata_values(collection)

st.subheader("📋 Filters")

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
if st.button("🔍 Search Documents", type="primary"):
    filters = {
        'project': project,
        'team': team,
        'week': week,
        'artifact_type': artifact_type
    }
    
    with st.spinner("Retrieving relevant chunks..."):
        chunks = retrieve_chunks(collection, filters)
    
    # Store in session state for summary generation
    st.session_state['chunks'] = chunks
    st.session_state['filters'] = filters
    
    # Display results
    st.success(f"Found {len(chunks)} relevant chunks")
    
    if chunks:
        st.subheader("📄 Retrieved Documents")
        
        # Group by source file
        files = {}
        for chunk in chunks:
            file_name = chunk['metadata'].get('file_name', 'Unknown')
            if file_name not in files:
                files[file_name] = []
            files[file_name].append(chunk)
        
        # Display by file
        for file_name, file_chunks in files.items():
            with st.expander(f"📁 {file_name} ({len(file_chunks)} chunks)"):
                st.write(f"**Project:** {file_chunks[0]['metadata'].get('project', 'Unknown')}")
                st.write(f"**Team:** {file_chunks[0]['metadata'].get('team', 'Unknown')}")
                st.write(f"**Week:** {file_chunks[0]['metadata'].get('week', 'Unknown')}")
                st.divider()
                
                for i, chunk in enumerate(file_chunks):
                    st.text_area(
                        f"Chunk {chunk['metadata'].get('chunk_index', i)}",
                        chunk['text'],
                        height=150,
                        key=f"{file_name}_{i}"
                    )
    else:
        st.info("No documents match your filters. Try adjusting your search criteria.")

# Generate 3x3 Summary button (only show if we have chunks)
if 'chunks' in st.session_state and st.session_state['chunks']:
    st.divider()
    
    if st.button("✨ Generate 3x3 Executive Summary", type="primary"):
        with st.spinner("Generating executive summary..."):
            summary = generate_3x3_summary(
                st.session_state['chunks'],
                st.session_state['filters']
            )
        
        if summary:
            st.subheader("📊 3x3 Executive Summary")
            
            # Display Wins
            st.markdown("### ✅ Wins")
            for i, win in enumerate(summary['wins'], 1):
                st.markdown(f"**{i}.** {win}")
            
            st.divider()
            
            # Display Upcoming
            st.markdown("### 📅 Upcoming")
            for i, item in enumerate(summary['upcoming'], 1):
                st.markdown(f"**{i}.** {item}")
            
            st.divider()
            
            # Display Risks
            st.markdown("### ⚠️ Risks")
            for i, risk in enumerate(summary['risks'], 1):
                st.markdown(f"**{i}.** {risk}")

# Show database stats
st.divider()
st.subheader("📊 Database Stats")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Chunks", collection.count())
with col2:
    st.metric("Unique Projects", len(metadata_values['projects']))
with col3:
    st.metric("Unique Teams", len(metadata_values['teams']))