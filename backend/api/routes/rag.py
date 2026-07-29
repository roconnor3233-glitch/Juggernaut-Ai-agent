"""
RAG (Retrieval-Augmented Generation) API routes.
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, Field

from utils.database import get_db
from utils.auth import get_current_active_user, require_role
from api.models.user import User, UserRole
from services.document_ingestion import get_ingestion_service
from utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


# Pydantic schemas
class DocumentIngestRequest(BaseModel):
    """Request to ingest a document."""
    text: str = Field(..., description="Document text content")
    metadata: dict = Field(..., description="Document metadata")
    collection: str = Field("juggernaut_docs", description="Collection name")
    doc_id: Optional[str] = Field(None, description="Optional custom document ID")


class DocumentIngestResponse(BaseModel):
    """Response after document ingestion."""
    doc_id: str
    chunks_created: int
    collection: str
    message: str


class SearchRequest(BaseModel):
    """Request to search documents."""
    query: str = Field(..., description="Search query")
    collection: str = Field("juggernaut_docs", description="Collection to search")
    n_results: int = Field(5, ge=1, le=20, description="Number of results")
    filter_metadata: Optional[dict] = Field(None, description="Metadata filter")


class SearchResult(BaseModel):
    """Single search result."""
    document: str
    metadata: dict
    distance: float


class SearchResponse(BaseModel):
    """Response with search results."""
    query: str
    results: List[SearchResult]
    total_results: int


class CollectionStats(BaseModel):
    """Statistics for a collection."""
    collection_name: str
    total_documents: int


# Routes
@router.post("/ingest", response_model=DocumentIngestResponse)
async def ingest_document(
    request: DocumentIngestRequest,
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.ANALYST]))
):
    """
    Ingest a document into the RAG system.
    
    Requires admin or analyst role.
    """
    try:
        service = get_ingestion_service(request.collection)
        doc_id = service.ingest_document(
            text=request.text,
            metadata=request.metadata,
            doc_id=request.doc_id
        )
        
        # Calculate number of chunks
        chunks = service.processor.chunk_text(request.text)
        
        logger.info(f"User {current_user.username} ingested document {doc_id}")
        
        return DocumentIngestResponse(
            doc_id=doc_id,
            chunks_created=len(chunks),
            collection=request.collection,
            message="Document ingested successfully"
        )
    except Exception as e:
        logger.error(f"Error ingesting document: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to ingest document"
        )


@router.post("/ingest/batch")
async def ingest_batch(
    documents: List[DocumentIngestRequest],
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.ANALYST]))
):
    """
    Ingest multiple documents in batch.
    
    Requires admin or analyst role.
    """
    try:
        results = []
        for doc_req in documents:
            service = get_ingestion_service(doc_req.collection)
            doc_id = service.ingest_document(
                text=doc_req.text,
                metadata=doc_req.metadata,
                doc_id=doc_req.doc_id
            )
            results.append({
                "doc_id": doc_id,
                "collection": doc_req.collection
            })
        
        logger.info(f"User {current_user.username} ingested {len(results)} documents")
        
        return {
            "status": "success",
            "documents_ingested": len(results),
            "results": results
        }
    except Exception as e:
        logger.error(f"Error in batch ingestion: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to ingest batch"
        )


@router.post("/search", response_model=SearchResponse)
async def search_documents(
    request: SearchRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Search for relevant documents using semantic search.
    
    Available to all authenticated users.
    """
    try:
        service = get_ingestion_service(request.collection)
        results = service.search(
            query=request.query,
            n_results=request.n_results,
            filter_metadata=request.filter_metadata
        )
        
        # Format results
        formatted_results = []
        if results.get("documents") and len(results["documents"]) > 0:
            docs = results["documents"][0]
            metadatas = results.get("metadatas", [[]])[0]
            distances = results.get("distances", [[]])[0]
            
            for i, doc in enumerate(docs):
                formatted_results.append(SearchResult(
                    document=doc,
                    metadata=metadatas[i] if i < len(metadatas) else {},
                    distance=distances[i] if i < len(distances) else 0.0
                ))
        
        logger.info(f"User {current_user.username} searched: '{request.query}'")
        
        return SearchResponse(
            query=request.query,
            results=formatted_results,
            total_results=len(formatted_results)
        )
    except Exception as e:
        logger.error(f"Error searching documents: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Search failed"
        )


@router.get("/collections/{collection_name}/stats", response_model=CollectionStats)
async def get_collection_stats(
    collection_name: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    Get statistics for a document collection.
    
    Available to all authenticated users.
    """
    try:
        service = get_ingestion_service(collection_name)
        stats = service.get_stats()
        
        return CollectionStats(**stats)
    except Exception as e:
        logger.error(f"Error getting collection stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get collection stats"
        )


@router.delete("/documents/{doc_id}")
async def delete_document(
    doc_id: str,
    collection: str = "juggernaut_docs",
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.ANALYST]))
):
    """
    Delete a document from the RAG system.
    
    Requires admin or analyst role.
    """
    try:
        service = get_ingestion_service(collection)
        service.delete_document(doc_id)
        
        logger.info(f"User {current_user.username} deleted document {doc_id}")
        
        return {
            "status": "success",
            "message": f"Document {doc_id} deleted successfully"
        }
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete document"
        )


@router.get("/collections")
async def list_collections(
    current_user: User = Depends(get_current_active_user)
):
    """
    List available document collections.
    
    Available to all authenticated users.
    """
    collections = [
        {
            "name": "juggernaut_docs",
            "description": "General documents"
        },
        {
            "name": "market_research",
            "description": "Market research and analysis"
        },
        {
            "name": "investor_profiles",
            "description": "Investor profiles and information"
        },
        {
            "name": "financial_reports",
            "description": "Financial reports and data"
        },
        {
            "name": "news_articles",
            "description": "News articles and updates"
        }
    ]
    
    return {
        "collections": collections,
        "total": len(collections)
    }

# Made with Bob
