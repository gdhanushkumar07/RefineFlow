import re
from typing import Optional, List, Dict, Tuple
from pydantic import BaseModel, Field
from rapidfuzz import fuzz


class ClassificationResult(BaseModel):
    dept: str = Field(default="PLUMBING", description="Department level")
    class_name: str = Field(default="FITTINGS", description="Class level")
    fine: str = Field(default="PIPE FITTINGS", description="Fine level")
    classpath: str = Field(default="PLUMBING > FITTINGS > PIPE FITTINGS", description="Full taxonomy path")
    confidence: float = Field(default=1.0, description="Classification confidence (0 - 1)")
    top_candidates: List[str] = Field(default_factory=list, description="Top retrieved candidate classpaths")


# Master Taxonomy Classpaths Directory (Fittings + Faucets)
TAXONOMY_CATALOG = [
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
        "primary_tokens": ["copper", "wrot", "sweat", "copper fitting", "wrot copper", "solder elbow"],
        "secondary_tokens": ["solder", "c x c"]
    },
    {
        "dept": "PLUMBING", "class": "FITTINGS", "fine": "BRASS FITTINGS",
        "classpath": "PLUMBING > FITTINGS > BRASS FITTINGS",
        "primary_tokens": ["brass fitting", "bronze fitting", "yellow brass"],
        "secondary_tokens": ["brass", "bronze"]
    },
    {
        "dept": "PLUMBING", "class": "FITTINGS", "fine": "PIPE FITTINGS",
        "classpath": "PLUMBING > FITTINGS > PIPE FITTINGS",
        "primary_tokens": ["pipe fitting", "fitting", "elbow", "tee", "nipple", "coupling", "adapter", "bushing", "union", "cross", "reducer"],
        "secondary_tokens": ["pipe"]
    },
    {
        "dept": "PLUMBING", "class": "FITTINGS", "fine": "TUBE FITTINGS",
        "classpath": "PLUMBING > FITTINGS > TUBE FITTINGS",
        "primary_tokens": ["tube fitting", "tubing fitting", "compression fitting"],
        "secondary_tokens": ["tube", "tubing", "compression", "flare", "push-to-connect"]
    },
    {
        "dept": "PLUMBING", "class": "FITTINGS", "fine": "HOSE FITTINGS",
        "classpath": "PLUMBING > FITTINGS > HOSE FITTINGS",
        "primary_tokens": ["hose fitting", "barb fitting", "camlock"],
        "secondary_tokens": ["hose", "barb", "quick disconnect"]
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
        "secondary_tokens": ["conduit", "emt", "rigid", "electrical", "box connector"]
    },
]

# Set of all valid classpaths for hard rejection validation
VALID_CLASSPATH_SET = {item["classpath"] for item in TAXONOMY_CATALOG}


def _fuzzy_classify(desc: str, default_item: Dict) -> Tuple[Dict, float]:
    """
    Rapidfuzz-based fallback classifier.
    Scores desc against all concatenated primary tokens per taxonomy item.
    Returns the best-matching item and its confidence.
    """
    if not desc:
        return default_item, 0.85

    best_item = default_item
    best_score = 0.0

    for item in TAXONOMY_CATALOG:
        token_blob = " ".join(item["primary_tokens"] + item["secondary_tokens"])
        score = fuzz.token_set_ratio(desc.lower(), token_blob.lower())
        if score > best_score:
            best_score = score
            best_item = item

    # Only accept fuzzy match if it clears 55% similarity threshold
    if best_score < 55:
        return default_item, 0.85

    confidence = round(0.55 + (best_score / 100.0) * 0.30, 2)
    return best_item, confidence


def retrieve_candidate_classpaths(desc: str, k: int = 3) -> List[Tuple[Dict[str, str], float]]:

    """
    Retrieves top-k matching taxonomy dicts with weighted scoring.
    Primary class tokens carry 3x weight over secondary material tokens.
    """
    if not desc:
        return [(TAXONOMY_CATALOG[4], 1.0)]

    desc_lower = desc.lower()
    scored_candidates = []

    for item in TAXONOMY_CATALOG:
        score = 0.0
        for p_tok in item["primary_tokens"]:
            if re.search(r"\b" + re.escape(p_tok) + r"\b", desc_lower):
                score += 3.0

        for s_tok in item["secondary_tokens"]:
            if re.search(r"\b" + re.escape(s_tok) + r"\b", desc_lower):
                score += 1.0

        scored_candidates.append((item, score))

    # Sort descending by score
    scored_candidates.sort(key=lambda x: x[1], reverse=True)
    return scored_candidates[:k]


def classify_fittings_product(desc: Optional[str], type_guess: Optional[str] = None) -> ClassificationResult:
    """
    Stage 4 — Category Taxonomy Classification Engine.
    Executes Candidate Retrieval -> Constrained Selector -> Hard Validation.
    Reject any classpath that is not in VALID_CLASSPATH_SET.
    """
    default_pipe_fittings = TAXONOMY_CATALOG[4]  # PIPE FITTINGS

    if not desc:
        return ClassificationResult(
            dept=default_pipe_fittings["dept"],
            class_name=default_pipe_fittings["class"],
            fine=default_pipe_fittings["fine"],
            classpath=default_pipe_fittings["classpath"],
            confidence=1.0,
            top_candidates=[default_pipe_fittings["classpath"]]
        )

    # 1. Retrieve Candidate Classpaths (Retrieve -> Select)
    candidates = retrieve_candidate_classpaths(desc, k=3)
    top_candidates_paths = [c[0]["classpath"] for c in candidates]

    best_item, best_score = candidates[0]

    # If top match score is 0, try rapidfuzz on the description before defaulting
    if best_score == 0.0:
        best_item, confidence = _fuzzy_classify(desc, default_pipe_fittings)
    else:
        confidence = min(0.98, 0.70 + (best_score / 10.0) * 0.3)

    # 2. Hard Constraint Validation: Ensure selection is in master valid taxonomy set
    assert best_item["classpath"] in VALID_CLASSPATH_SET, f"Invalid classpath rejected: {best_item['classpath']}"

    return ClassificationResult(
        dept=best_item["dept"],
        class_name=best_item["class"],
        fine=best_item["fine"],
        classpath=best_item["classpath"],
        confidence=round(confidence, 2),
        top_candidates=top_candidates_paths
    )
