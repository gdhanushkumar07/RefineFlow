import os
import json
import re
from typing import Optional, List, Dict, Tuple, Any
from pydantic import BaseModel, Field


class ClassificationResult(BaseModel):
    dept: str = Field(default="PLUMBING", description="Department level")
    class_name: str = Field(default="FITTINGS", description="Class level")
    fine: str = Field(default="PIPE FITTINGS", description="Fine level")
    classpath: str = Field(default="PLUMBING > FITTINGS > PIPE FITTINGS", description="Full taxonomy path")
    confidence: float = Field(default=1.0, description="Classification confidence (0 - 1)")
    candidate_paths: List[str] = Field(default_factory=list, description="Top retrieved candidate classpaths")
    top_candidates: List[str] = Field(default_factory=list, description="Backwards compatible top candidates alias")


def load_taxonomy_master() -> List[Dict[str, Any]]:
    ref_path = os.path.join(os.path.dirname(__file__), "../data/reference/taxonomy_master.json")
    if os.path.exists(ref_path):
        with open(ref_path, "r", encoding="utf-8") as f:
            return json.load(f)

    # Fallback default taxonomy catalog
    return [
        {
            "dept": "PLUMBING", "class": "FAUCETS & SINK ACCESSORIES", "fine": "FAUCETS",
            "classpath": "PLUMBING > FAUCETS & SINK ACCESSORIES > FAUCETS",
            "primary_tokens": ["faucet", "lavatory faucet", "kitchen faucet", "pull-down faucet", "touchless faucet", "sink faucet"],
            "secondary_tokens": ["spout", "aerator", "handle", "gpm", "deck mount"]
        },
        {
            "dept": "PLUMBING", "class": "VALVES", "fine": "PIPE VALVES",
            "classpath": "PLUMBING > VALVES > PIPE VALVES",
            "primary_tokens": ["valve", "ball valve", "gate valve", "check valve", "butterfly valve", "relief valve"],
            "secondary_tokens": ["brass valve", "stainless valve"]
        },
        {
            "dept": "PLUMBING", "class": "FITTINGS", "fine": "COPPER FITTINGS",
            "classpath": "PLUMBING > FITTINGS > COPPER FITTINGS",
            "primary_tokens": ["copper", "wrot", "sweat", "copper fitting", "wrot copper", "solder elbow", "c x c"],
            "secondary_tokens": ["solder", "cxc"]
        },
        {
            "dept": "PLUMBING", "class": "FITTINGS", "fine": "BRASS FITTINGS",
            "classpath": "PLUMBING > FITTINGS > BRASS FITTINGS",
            "primary_tokens": ["brass fitting", "bronze fitting", "yellow brass", "red brass"],
            "secondary_tokens": ["brass", "bronze"]
        },
        {
            "dept": "PLUMBING", "class": "FITTINGS", "fine": "PIPE FITTINGS",
            "classpath": "PLUMBING > FITTINGS > PIPE FITTINGS",
            "primary_tokens": ["pipe fitting", "fitting", "elbow", "tee", "nipple", "coupling", "adapter", "bushing", "union", "cross", "reducer"],
            "secondary_tokens": ["pipe", "malleable", "iron", "steel"]
        },
        {
            "dept": "PLUMBING", "class": "FITTINGS", "fine": "TUBE FITTINGS",
            "classpath": "PLUMBING > FITTINGS > TUBE FITTINGS",
            "primary_tokens": ["tube fitting", "tubing fitting", "compression fitting", "push-to-connect", "propress"],
            "secondary_tokens": ["tube", "tubing", "compression", "flare"]
        },
        {
            "dept": "PLUMBING", "class": "FITTINGS", "fine": "HOSE FITTINGS",
            "classpath": "PLUMBING > FITTINGS > HOSE FITTINGS",
            "primary_tokens": ["hose fitting", "barb fitting", "camlock"],
            "secondary_tokens": ["hose", "barb"]
        },
        {
            "dept": "PLUMBING", "class": "FITTINGS", "fine": "PLASTIC FITTINGS",
            "classpath": "PLUMBING > FITTINGS > PLASTIC FITTINGS",
            "primary_tokens": ["plastic fitting", "pvc fitting", "cpvc fitting"],
            "secondary_tokens": ["pvc", "cpvc", "abs", "polypropylene", "pex"]
        },
        {
            "dept": "ELECTRICAL", "class": "FITTINGS", "fine": "CONDUIT FITTINGS",
            "classpath": "ELECTRICAL > FITTINGS > CONDUIT FITTINGS",
            "primary_tokens": ["conduit fitting", "electrical fitting"],
            "secondary_tokens": ["conduit", "emt", "rigid", "electrical"]
        }
    ]


TAXONOMY_CATALOG = load_taxonomy_master()
VALID_CLASSPATH_SET = {item["classpath"] for item in TAXONOMY_CATALOG}


def retrieve_candidate_classpaths(desc: str, k: int = 4) -> List[Tuple[Dict[str, Any], float]]:
    """
    Retrieves top-k matching taxonomy candidates from master catalog using token weighting:
    Primary tokens: 3.5x weight
    Secondary tokens: 1.0x weight
    """
    if not desc:
        default_item = next((item for item in TAXONOMY_CATALOG if item["fine"] == "PIPE FITTINGS"), TAXONOMY_CATALOG[0])
        return [(default_item, 1.0)]

    desc_lower = desc.lower()
    scored_candidates = []

    for item in TAXONOMY_CATALOG:
        score = 0.0
        for p_tok in item.get("primary_tokens", []):
            if re.search(r"\b" + re.escape(p_tok) + r"\b", desc_lower):
                score += 3.5

        for s_tok in item.get("secondary_tokens", []):
            if re.search(r"\b" + re.escape(s_tok) + r"\b", desc_lower):
                score += 1.0

        scored_candidates.append((item, score))

    scored_candidates.sort(key=lambda x: x[1], reverse=True)
    return scored_candidates[:k]


def classify_fittings_product(desc: Optional[str], type_guess: Optional[str] = None) -> ClassificationResult:
    """
    Stage 4 — Constrained Taxonomy Classification.
    Flow: Raw product -> Candidate retrieval -> Top-K candidate classpaths -> Hard LOV validation.
    Guarantees selected classpath exists in VALID_CLASSPATH_SET.
    """
    default_pipe_fittings = next((item for item in TAXONOMY_CATALOG if item["fine"] == "PIPE FITTINGS"), TAXONOMY_CATALOG[0])

    if not desc or not str(desc).strip():
        return ClassificationResult(
            dept=default_pipe_fittings["dept"],
            class_name=default_pipe_fittings["class"],
            fine=default_pipe_fittings["fine"],
            classpath=default_pipe_fittings["classpath"],
            confidence=1.0,
            candidate_paths=[default_pipe_fittings["classpath"]],
            top_candidates=[default_pipe_fittings["classpath"]],
        )

    # 1. Candidate Retrieval
    candidates = retrieve_candidate_classpaths(desc, k=4)
    candidate_paths = [c[0]["classpath"] for c in candidates]

    best_item, best_score = candidates[0]

    # If score is 0, fall back to default PIPE FITTINGS or first candidate
    if best_score == 0.0:
        best_item = default_pipe_fittings
        confidence = 0.75
    else:
        confidence = min(0.99, 0.70 + (best_score / 12.0) * 0.30)

    # 2. Hard validation: Reject any classpath outside master catalog
    if best_item["classpath"] not in VALID_CLASSPATH_SET:
        # Fallback to default valid classpath
        best_item = default_pipe_fittings
        confidence = 0.50

    return ClassificationResult(
        dept=best_item["dept"],
        class_name=best_item["class"],
        fine=best_item["fine"],
        classpath=best_item["classpath"],
        confidence=round(confidence, 2),
        candidate_paths=candidate_paths,
        top_candidates=candidate_paths,
    )
