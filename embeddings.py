from langchain.text_splitter import RecursiveCharacterTextSplitter
from anthropic import Anthropic
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def chunk_text(text, chunk_size=2000, chunk_overlap=200):
    """
    Split text into chunks for embedding.
    
    Args:
        text: The text to chunk
        chunk_size: Target size of each chunk (characters)
        chunk_overlap: Overlap between chunks (characters)
    
    Returns:
        List of text chunks
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    
    chunks = text_splitter.split_text(text)
    return chunks

def extract_metadata_from_text(text):
    """
    Use Claude API to extract metadata from document text.
    
    Returns: dict with project, team, week, artifact_type
    """
    # Initialize Claude client
    client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    
    # Create prompt for metadata extraction
    prompt = f"""Analyze this document and extract the following metadata:
- Project name (e.g., "Azure AI", "Project Tempest")
- Team name (e.g., "Engineering", "Product", "Marketing")
- Week or date (e.g., "Week of Jan 15", "January 2026")
- Artifact type (e.g., "Status Report", "Meeting Notes", "Project Update")

If any field cannot be determined from the text, respond with "Unknown".

Document text (first 2000 characters):
{text[:2000]}

Respond ONLY in this exact format:
Project: [project name]
Team: [team name]
Week: [week/date]
Type: [artifact type]"""
    
    # Call Claude API
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=200,
        messages=[{"role": "user", "content": prompt}]
    )
    
    # Parse response
    response_text = response.content[0].text
    
    metadata = {
        "project": "Unknown",
        "team": "Unknown",
        "week": "Unknown",
        "artifact_type": "Unknown"
    }
    
    # Extract values from response
    for line in response_text.split('\n'):
        if line.startswith('Project:'):
            metadata['project'] = line.replace('Project:', '').strip()
        elif line.startswith('Team:'):
            metadata['team'] = line.replace('Team:', '').strip()
        elif line.startswith('Week:'):
            metadata['week'] = line.replace('Week:', '').strip()
        elif line.startswith('Type:'):
            metadata['artifact_type'] = line.replace('Type:', '').strip()
    
    return metadata