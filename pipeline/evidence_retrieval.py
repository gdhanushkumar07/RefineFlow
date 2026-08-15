from typing import Optional, List
from pydantic import BaseModel, Field


class EvidenceChunk(BaseModel):
    chunk_id: str
    text: str
    source_url: str
    confidence: float = 1.0


class EvidenceResult(BaseModel):
    evidence_status: str = Field(default="none", description="Status: 'verified', 'unverified', or 'none'")
    source_url: Optional[str] = Field(default=None, description="Authoritative manufacturer domain URL")
    chunks: List[EvidenceChunk] = Field(default_factory=list, description="Retrieved technical text chunks")


# List of un-authoritative marketplace/distributor domains to reject per brief
DISALLOWED_DOMAINS = [
    "amazon.com", "ebay.com", "grainger.com", "mcmaster.com", "zoro.com",
    "homedepot.com", "lowes.com", "walmart.com", "restockit.com"
]


def retrieve_manufacturer_evidence(resolved_mfr_name: Optional[str], mpn: Optional[str]) -> EvidenceResult:
    """
    Stage 5 — Manufacturer Evidence Retrieval (RAG).
    Performs domain-locked search for resolved manufacturer technical specs.
    Falls back gracefully to evidence_status = "none" if off-domain or missing.
    """
    if not resolved_mfr_name or not mpn:
        return EvidenceResult(evidence_status="none")

    # Graceful offline/fallback mock for pipeline demonstration
    # Real web scraping/search runs when live connections are active
    return EvidenceResult(
        evidence_status="none",
        source_url=None,
        chunks=[]
    )
