"""FastAPI application package for TechAssist AI."""

from techassist.api.app import HealthResponse, app, create_app
from techassist.api.schemas import (
    AskRequest,
    AskResponse,
    CitationItem,
    CorporaResponse,
    ErrorDetailResponse,
    EvidenceItem,
    ModelIdentityMetadata,
)
from techassist.api.service import RAGService

__all__ = [
    "AskRequest",
    "AskResponse",
    "CitationItem",
    "CorporaResponse",
    "ErrorDetailResponse",
    "EvidenceItem",
    "HealthResponse",
    "ModelIdentityMetadata",
    "RAGService",
    "app",
    "create_app",
]
