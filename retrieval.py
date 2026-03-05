from database import initialize_chromadb

def get_unique_metadata_values(collection):
    """
    Get all unique values for each metadata field.
    Returns dict with lists of unique values.
    """
    results = collection.get()
    
    projects = set()
    teams = set()
    weeks = set()
    types = set()
    
    for metadata in results['metadatas']:
        if metadata.get('project'):
            projects.add(metadata['project'])
        if metadata.get('team'):
            teams.add(metadata['team'])
        if metadata.get('week'):
            weeks.add(metadata['week'])
        if metadata.get('artifact_type'):
            types.add(metadata['artifact_type'])
    
    return {
        'projects': sorted(list(projects)),
        'teams': sorted(list(teams)),
        'weeks': sorted(list(weeks)),
        'types': sorted(list(types))
    }

def retrieve_chunks(collection, filters):
    """
    Retrieve chunks based on metadata filters.
    
    Args:
        collection: ChromaDB collection
        filters: Dict with project, team, week, artifact_type
    
    Returns:
        List of relevant chunks with metadata
    """
    # Build list of filter conditions
    conditions = []
    
    if filters.get('project') and filters['project'] != "All":
        conditions.append({'project': filters['project']})
    
    if filters.get('team') and filters['team'] != "All":
        conditions.append({'team': filters['team']})
    
    if filters.get('week') and filters['week'] != "All":
        conditions.append({'week': filters['week']})
    
    if filters.get('artifact_type') and filters['artifact_type'] != "All":
        conditions.append({'artifact_type': filters['artifact_type']})
    
    # Query ChromaDB with filters
    if len(conditions) == 0:
        # No filters - get all
        results = collection.get()
    elif len(conditions) == 1:
        # Single filter
        results = collection.get(where=conditions[0])
    else:
        # Multiple filters - use $and operator
        results = collection.get(where={"$and": conditions})
    
    # Format results
    chunks = []
    for i in range(len(results['ids'])):
        chunks.append({
            'id': results['ids'][i],
            'text': results['documents'][i],
            'metadata': results['metadatas'][i]
        })
    
    return chunks