"""Small session-local document store used by the public proof of concept."""

from __future__ import annotations


class InMemoryCollection:
    def __init__(self):
        self._records = {}

    def count(self):
        return len(self._records)

    def upsert(self, documents, metadatas, ids):
        for record_id, document, metadata in zip(ids, documents, metadatas):
            self._records[record_id] = {
                "document": document,
                "metadata": metadata,
            }

    def get(self, where=None):
        records = []
        for record_id, record in self._records.items():
            if where is None or _matches(record["metadata"], where):
                records.append((record_id, record))
        return {
            "ids": [record_id for record_id, _ in records],
            "documents": [record["document"] for _, record in records],
            "metadatas": [record["metadata"] for _, record in records],
        }


def _matches(metadata, condition):
    if "$and" in condition:
        return all(_matches(metadata, item) for item in condition["$and"])
    return all(metadata.get(key) == value for key, value in condition.items())


def initialize_chromadb():
    """Keep the legacy function name while returning isolated session storage."""
    return InMemoryCollection()


def add_document_to_db(collection, chunks, metadata, file_name):
    ids = [f"{file_name}_chunk_{index}" for index in range(len(chunks))]
    metadatas = []
    for index in range(len(chunks)):
        chunk_metadata = metadata.copy()
        chunk_metadata["file_name"] = file_name
        chunk_metadata["chunk_index"] = str(index)
        metadatas.append(chunk_metadata)
    collection.upsert(documents=chunks, metadatas=metadatas, ids=ids)
    return len(chunks)
