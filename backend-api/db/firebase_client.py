"""Firebase client abstraction providing simple CRUD operations for Firestore."""

from __future__ import annotations

import asyncio
import logging
from functools import lru_cache
from typing import Any, Dict, List, Optional

from google.cloud import firestore

from core.config import Settings, get_settings
from core.security import initialize_firebase_app

logger = logging.getLogger(__name__)


class FirebaseClient:
    """Simple CRUD wrapper around Firestore to abstract away the Firebase SDK syntax."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client: Optional[firestore.Client] = None
        initialize_firebase_app(settings)

    def _get_client(self) -> firestore.Client:
        """Lazy initialization of Firestore client."""
        if self._client is None:
            self._client = firestore.Client(project=self._settings.firebase_project_id)
        return self._client

    @staticmethod
    async def create(collection: str, document_id: str, data: Dict[str, Any]) -> str:
        """Create a document in a collection."""
        client = get_firebase_client()
        doc_ref = client._get_client().collection(collection).document(document_id)
        await asyncio.to_thread(doc_ref.set, data)
        logger.debug(f"Document created in {collection}", extra={"document_id": document_id})
        return document_id

    @staticmethod
    async def get(collection: str, document_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a document by ID."""
        client = get_firebase_client()
        doc_ref = client._get_client().collection(collection).document(document_id)
        doc = await asyncio.to_thread(doc_ref.get)
        if not doc.exists:
            return None
        data = doc.to_dict()
        if data is not None:
            data["id"] = document_id
        return data

    @staticmethod
    async def update(collection: str, document_id: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a document with partial data."""
        client = get_firebase_client()
        doc_ref = client._get_client().collection(collection).document(document_id)
        await asyncio.to_thread(doc_ref.update, data)
        doc = await asyncio.to_thread(doc_ref.get)
        if not doc.exists:
            return None
        updated_data = doc.to_dict()
        if updated_data is not None:
            updated_data["id"] = document_id
        return updated_data

    @staticmethod
    async def delete(collection: str, document_id: str) -> None:
        """Delete a document from a collection."""
        client = get_firebase_client()
        doc_ref = client._get_client().collection(collection).document(document_id)
        await asyncio.to_thread(doc_ref.delete)
        logger.debug(f"Document deleted from {collection}", extra={"document_id": document_id})

    @staticmethod
    async def query(
        collection: str,
        filters: Optional[List[tuple[str, str, Any]]] = None,
        order_by: Optional[tuple[str, str]] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Query documents with optional filters, ordering, and limit.
        
        Args:
            collection: Collection name
            filters: List of (field, operator, value) tuples, e.g. [("user_id", "==", "123")]
            order_by: Tuple of (field, direction) where direction is "ASCENDING" or "DESCENDING"
            limit: Maximum number of documents to return
        """
        client = get_firebase_client()
        query = client._get_client().collection(collection)
        
        if filters:
            for field, operator, value in filters:
                query = query.where(field, operator, value)
        
        if order_by:
            field, direction = order_by
            query = query.order_by(field, direction=direction)
        
        if limit:
            query = query.limit(limit)
        
        docs = await asyncio.to_thread(lambda: list(query.stream()))
        results: List[Dict[str, Any]] = []
        for doc in docs:
            data = doc.to_dict()
            if data is None:
                continue
            data["id"] = doc.id
            results.append(data)
        
        return results


@lru_cache(maxsize=1)
def get_firebase_client(settings: Settings | None = None) -> FirebaseClient:
    """Get or create a singleton Firebase client instance."""
    settings = settings or get_settings()
    return FirebaseClient(settings)
