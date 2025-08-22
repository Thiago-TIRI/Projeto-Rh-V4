
from typing import Dict, Any

WEIGHTS = {
    "M": 0.40,
    "S": 0.10,
    "L": 0.10,
    "Y": 0.15,
    "F": 0.10,
    "N": 0.10,
    "O": 0.05,
}

def clamp(x: float) -> int:
    x = max(0, min(100, round(x)))
    return int(x)

def compute_temperature(breakdown: Dict[str, Any]) -> int:
    M = breakdown.get("must_have", {}).get("score", 0) or 0
    S = breakdown.get("seniority", {}).get("score", 0) or 0
    L = breakdown.get("localizacao_idioma", {}).get("score", 0) or 0
    Y = breakdown.get("anos_experiencia", {}).get("score", 0) or 0
    F = breakdown.get("formacao", {}).get("score", 0) or 0
    N = breakdown.get("nice_to_have", {}).get("score", 0) or 0
    O = breakdown.get("outros", {}).get("score", 0) or 0

    score = (
        WEIGHTS["M"] * M +
        WEIGHTS["S"] * S +
        WEIGHTS["L"] * L +
        WEIGHTS["Y"] * Y +
        WEIGHTS["F"] * F +
        WEIGHTS["N"] * N +
        WEIGHTS["O"] * O
    )

    if M < 30:
        score = min(49, score)

    return clamp(score)
