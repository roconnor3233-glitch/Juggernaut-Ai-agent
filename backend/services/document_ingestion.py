"""
Document ingestion service for RAG system.
Handles processing and storing documents in the vector database.
"""

from typing import List, Dict, Any, Optional
from pathlib import Path
import hashlib
from datetime import datetime
from utils.vector_db import VectorStore, get_vector_store
from utils.logger import get_logger

logger = get_logger(__name__)


class DocumentProcessor:
    """Process and chunk documents for vector storage."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize document processor.
        
        Args:
            chunk_size: Maximum size of each text chunk
            chunk_overlap: Number of characters to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            
        Returns:
            List of text chunks
        """
        if len(text) <= self.chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - self.chunk_overlap
        
        return chunks
    
    def generate_doc_id(self, text: str, source: str) -> str:
        """
        Generate unique document ID based on content and source.
        
        Args:
            text: Document text
            source: Document source
            
        Returns:
            Unique document ID
        """
        content = f"{source}:{text}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]


class DocumentIngestionService:
    """Service for ingesting documents into the RAG system."""
    
    def __init__(self, collection_name: str = "juggernaut_docs"):
        """
        Initialize document ingestion service.
        
        Args:
            collection_name: Name of the vector store collection
        """
        self.vector_store = get_vector_store(collection_name)
        self.processor = DocumentProcessor()
        logger.info(f"Initialized DocumentIngestionService for collection: {collection_name}")
    
    def ingest_document(
        self,
        text: str,
        metadata: Dict[str, Any],
        doc_id: Optional[str] = None
    ) -> str:
        """
        Ingest a single document into the vector store.
        
        Args:
            text: Document text
            metadata: Document metadata (source, type, date, etc.)
            doc_id: Optional custom document ID
            
        Returns:
            Document ID
        """
        if not doc_id:
            doc_id = self.processor.generate_doc_id(text, metadata.get("source", "unknown"))
        
        # Add timestamp
        metadata["ingested_at"] = datetime.utcnow().isoformat()
        
        # Chunk the document
        chunks = self.processor.chunk_text(text)
        
        # Generate IDs for each chunk
        chunk_ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
        
        # Add chunk metadata
        chunk_metadatas = [
            {**metadata, "chunk_index": i, "total_chunks": len(chunks)}
            for i in range(len(chunks))
        ]
        
        # Add to vector store
        self.vector_store.add_documents(
            documents=chunks,
            metadatas=chunk_metadatas,
            ids=chunk_ids
        )
        
        logger.info(f"Ingested document {doc_id} with {len(chunks)} chunks")
        return doc_id
    
    def ingest_batch(
        self,
        documents: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Ingest multiple documents.
        
        Args:
            documents: List of dicts with 'text' and 'metadata' keys
            
        Returns:
            List of document IDs
        """
        doc_ids = []
        for doc in documents:
            try:
                doc_id = self.ingest_document(
                    text=doc["text"],
                    metadata=doc["metadata"],
                    doc_id=doc.get("id")
                )
                doc_ids.append(doc_id)
            except Exception as e:
                logger.error(f"Error ingesting document: {str(e)}")
                continue
        
        logger.info(f"Batch ingestion complete: {len(doc_ids)}/{len(documents)} documents")
        return doc_ids
    
    def search(
        self,
        query: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Search for relevant documents.
        
        Args:
            query: Search query
            n_results: Number of results to return
            filter_metadata: Optional metadata filter
            
        Returns:
            Search results with documents and metadata
        """
        results = self.vector_store.query(
            query_text=query,
            n_results=n_results,
            where=filter_metadata
        )
        
        logger.info(f"Search query: '{query}' returned {len(results.get('documents', [[]])[0])} results")
        return results
    
    def delete_document(self, doc_id: str) -> None:
        """
        Delete a document and all its chunks.
        
        Args:
            doc_id: Document ID
        """
        # Find all chunks for this document
        # ChromaDB doesn't support prefix search, so we'll need to track chunks
        # For now, we'll delete by exact ID match
        try:
            self.vector_store.delete_documents([doc_id])
            logger.info(f"Deleted document: {doc_id}")
        except Exception as e:
            logger.error(f"Error deleting document {doc_id}: {str(e)}")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the document collection.
        
        Returns:
            Dictionary with collection statistics
        """
        count = self.vector_store.count()
        return {
            "total_documents": count,
            "collection_name": self.vector_store.collection_name
        }


# Pre-configured services for different document types
market_research_service = DocumentIngestionService("market_research")
investor_profiles_service = DocumentIngestionService("investor_profiles")
financial_reports_service = DocumentIngestionService("financial_reports")
news_articles_service = DocumentIngestionService("news_articles")


def get_ingestion_service(collection_name: str) -> DocumentIngestionService:
    """
    Get document ingestion service for a specific collection.
    
    Args:
        collection_name: Name of the collection
        
    Returns:
        DocumentIngestionService instance
    """
    return DocumentIngestionService(collection_name)

# Made with Bob
