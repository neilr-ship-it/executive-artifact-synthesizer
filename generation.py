from anthropic import Anthropic

from guardrails import get_secret

def _demo_summary(chunks):
    """Create a no-cost extractive preview without sending data to an API."""
    sentences = []
    for chunk in chunks:
        for sentence in chunk["text"].replace("\n", " ").split(". "):
            sentence = sentence.strip(" -\n\t")
            if 30 <= len(sentence) <= 240 and sentence not in sentences:
                sentences.append(sentence)
    padded = (sentences + ["No additional detail was identified in the selected documents."] * 6)[:6]
    return {
        "wins": padded[:2],
        "upcoming": padded[2:4],
        "risks": padded[4:6],
    }


def generate_3x3_summary(chunks, filters, use_ai=True):
    """
    Generate a 3x3 executive summary from retrieved chunks.
    
    Args:
        chunks: List of chunk dicts with text and metadata
        filters: Dict with applied filters (for context)
    
    Returns:
        Dict with wins, upcoming, risks
    """
    if not chunks:
        return None
    
    api_key = get_secret("ANTHROPIC_API_KEY")
    if not use_ai or not api_key:
        return _demo_summary(chunks)

    # Prepare context from chunks
    context = ""
    for i, chunk in enumerate(chunks):
        file_name = chunk['metadata'].get('file_name', 'Unknown')
        context += f"\n--- Chunk {i+1} from {file_name} ---\n"
        context += chunk['text']
        context += "\n"
    
    # Build filter context
    filter_context = []
    if filters.get('project') and filters['project'] != "All":
        filter_context.append(f"Project: {filters['project']}")
    if filters.get('team') and filters['team'] != "All":
        filter_context.append(f"Team: {filters['team']}")
    if filters.get('week') and filters['week'] != "All":
        filter_context.append(f"Period: {filters['week']}")
    
    filter_str = ", ".join(filter_context) if filter_context else "All documents"
    
    # Create synthesis prompt
    prompt = f"""You are an executive synthesis agent for Microsoft.

Based on these document chunks from: {filter_str}

{context}

Generate a 3x3 Executive Summary with:

**WINS** (2-4 items):
- Key accomplishments, progress, or positive developments
- Format: Brief title + 1-2 sentence description
- Focus on completed work and measurable achievements

**UPCOMING** (2-4 items):
- Next steps, pending decisions, or planned activities
- Format: Brief title + 1-2 sentence description
- Include target dates if mentioned
- Focus on actionable items

**RISKS** (2-4 items):
- Blockers, concerns, challenges, or dependencies
- Format: Brief title + 1-2 sentence description
- Focus on issues that need attention or mitigation

Guidelines:
- Synthesize information across all provided chunks
- If multiple chunks mention the same item, consolidate it into one point
- Prioritize the most important/critical items
- Use clear, executive-ready language
- Keep each item concise (2-3 sentences max)

Respond ONLY with the formatted summary. Use this exact format:

WINS:
1. [Title]: [Description]
2. [Title]: [Description]

UPCOMING:
1. [Title]: [Description]
2. [Title]: [Description]

RISKS:
1. [Title]: [Description]
2. [Title]: [Description]"""
    
    # Call Claude API
    client = Anthropic(api_key=api_key, timeout=45.0, max_retries=1)
    
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )
    
    # Parse response
    summary_text = response.content[0].text
    
    # Parse into structured format
    summary = parse_3x3_response(summary_text)
    
    return summary

def parse_3x3_response(text):
    """
    Parse Claude's response into structured wins/upcoming/risks.
    """
    wins = []
    upcoming = []
    risks = []
    
    current_section = None
    current_item = ""
    
    for line in text.split('\n'):
        line = line.strip()
        
        if line.upper().startswith('WINS'):
            current_section = 'wins'
            continue
        elif line.upper().startswith('UPCOMING'):
            current_section = 'upcoming'
            continue
        elif line.upper().startswith('RISKS'):
            current_section = 'risks'
            continue
        
        # Check if line starts with number (new item)
        if line and (line[0].isdigit() or line.startswith('-')):
            # Save previous item
            if current_item and current_section:
                if current_section == 'wins':
                    wins.append(current_item.strip())
                elif current_section == 'upcoming':
                    upcoming.append(current_item.strip())
                elif current_section == 'risks':
                    risks.append(current_item.strip())
            
            # Start new item (remove numbering)
            current_item = line.lstrip('0123456789.-) ').strip()
        elif line and current_section:
            # Continue current item
            current_item += " " + line
    
    # Don't forget last item
    if current_item and current_section:
        if current_section == 'wins':
            wins.append(current_item.strip())
        elif current_section == 'upcoming':
            upcoming.append(current_item.strip())
        elif current_section == 'risks':
            risks.append(current_item.strip())
    
    return {
        'wins': wins,
        'upcoming': upcoming,
        'risks': risks
    }
