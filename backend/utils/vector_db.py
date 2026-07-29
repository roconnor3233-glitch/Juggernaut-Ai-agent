"""
Vector database utilities using ChromaDB for RAG system.
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
from pathlib import Path
from config.settings import get_settings

settings = get_settings()

# H02: allow_reset=False prevents the /reset API from wiping the DB in production
# H22: use configurable path from settings instead of hardcoded Docker path
_chroma_path = Path(settings.chroma_persist_directory)
_chroma_path.mkdir(parents=True, exist_ok=True)

client = chromadb.PersistentClient(
    path=str(_chroma_path),
    settings=Settings(
        anonymized_telemetry=False,
        allow_reset=False
    )
)


class VectorStore:
    """Vector store for document embeddings and similarity search."""
    
    def __init__(self, collection_name: str = "juggernaut_docs"):
        """
        Initialize vector store with a collection.
        
        Args:
            collection_name: Name of the ChromaDB collection
        """
        self.collection_name = collection_name
        self.collection = client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Juggernaut AI Agent document store"}
        )
    
    def add_documents(
        self,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: List[str]
    ) -> None:
        """
        Add documents to the vector store.
        
        Args:
            documents: List of document texts
            metadatas: List of metadata dicts for each document
            ids: List of unique IDs for each document
        """
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
    
    def query(
        self,
        query_text: str,
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query the vector store for similar documents.
        
        Args:
            query_text: Query text to search for
            n_results: Number of results to return
            where: Optional metadata filter
            
        Returns:
            Dictionary with query results including documents, distances, and metadata
        """
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results,
            where=where
        )
        return results
    
    def get_by_ids(self, ids: List[str]) -> Dict[str, Any]:
        """
        Get documents by their IDs.
        
        Args:
            ids: List of document IDs
            
        Returns:
            Dictionary with documents and metadata
        """
        return self.collection.get(ids=ids)
    
    def update_documents(
        self,
        ids: List[str],
        documents: Optional[List[str]] = None,
        metadatas: Optional[List[Dict[str, Any]]] = None
    ) -> None:
        """
        Update existing documents.
        
        Args:
            ids: List of document IDs to update
            documents: Optional new document texts
            metadatas: Optional new metadata
        """
        self.collection.update(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )
    
    def delete_documents(self, ids: List[str]) -> None:
        """
        Delete documents by IDs.
        
        Args:
            ids: List of document IDs to delete
        """
        self.collection.delete(ids=ids)
    
    def count(self) -> int:
        """Get total number of documents in collection."""
        return self.collection.count()
    
    def reset(self) -> None:
        """Reset the collection (delete all documents)."""
        client.delete_collection(self.collection_name)
        self.collection = client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "Juggernaut AI Agent document store"}
        )


# Collection-specific stores
market_research_store = VectorStore("market_research")
investor_profiles_store = VectorStore("investor_profiles")
financial_reports_store = VectorStore("financial_reports")
news_articles_store = VectorStore("news_articles")


def get_vector_store(collection_name: str) -> VectorStore:
    """
    Get or create a vector store for a specific collection.
    
    Args:
        collection_name: Name of the collection
        
    Returns:
        VectorStore instance
    """
    return VectorStore(collection_name)

# Made with Bob
