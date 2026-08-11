from anthropic import Anthropic

from guardrails import get_secret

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
    if chunk_size <= 0 or chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("Chunk size must be positive and overlap must be smaller.")
    chunks = []
    start = 0
    while start < len(text):
        target_end = min(start + chunk_size, len(text))
        end = target_end
        if target_end < len(text):
            candidates = [
                text.rfind(separator, start + chunk_size // 2, target_end)
                for separator in ("\n\n", "\n", ". ", " ")
            ]
            boundary = max(candidates)
            if boundary > start:
                end = boundary + 1
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(end - chunk_overlap, start + 1)
    return chunks

def _fallback_metadata(text):
    """Return useful, deterministic metadata when paid AI is disabled."""
    first_line = next((line.strip() for line in text.splitlines() if line.strip()), "Unknown")
    return {
        "project": first_line[:80],
        "team": "Unknown",
        "week": "Unknown",
        "artifact_type": "Unknown",
    }


def extract_metadata_from_text(text, use_ai=True):
    """
    Use Claude API to extract metadata from document text.
    
    Returns: dict with project, team, week, artifact_type
    """
    # Initialize Claude client
    api_key = get_secret("ANTHROPIC_API_KEY")
    if not use_ai or not api_key:
        return _fallback_metadata(text)
    client = Anthropic(api_key=api_key, timeout=30.0, max_retries=1)
    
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
