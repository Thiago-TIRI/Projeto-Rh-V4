# llm.py — versão corrigida
import os, json
from typing import Any, Dict, List
from openai import OpenAI

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
client = OpenAI()

SYSTEM = (
    "Você é um analista de RH. Compare currículos com os requisitos da vaga e "
    "retorne apenas JSON válido com score (0-100), summary, matched_skills e score_breakdown."
)

def _build_prompt(resume_text: str, requirements: Dict[str, Any]) -> str:
    must = ", ".join(requirements.get("must_have", []))
    nice = ", ".join(requirements.get("nice_to_have", []))
    seniority = str(requirements.get("seniority") or "")
    languages = ", ".join(requirements.get("languages", []))
    years_min = requirements.get("years_min")

    return (
        "Avalie o currículo a seguir contra os requisitos da vaga.\n\n"
        f"Requisitos obrigatórios: {must}\n"
        f"Requisitos desejáveis: {nice}\n"
        f"Seniority: {seniority}\n"
        f"Idiomas: {languages}\n"
        f"Experiência mínima (anos): {years_min}\n\n"
        "Currículo (texto):\n"
        f"{resume_text}\n\n"
        "Responda APENAS em JSON no formato:\n"
        "{\n"
        '  "score": 0-100,\n'
        '  "summary": "resumo em 3-5 linhas",\n'
        '  "matched_skills": ["..."],\n'
        '  "score_breakdown": {\n'
        '     "must_have": 0-100,\n'
        '     "nice_to_have": 0-100,\n'
        '     "seniority": 0-100,\n'
        '     "idiomas": 0-100,\n'
        '     "experiencia": 0-100\n'
        "  }\n"
        "}"
    )

def _safe_json_loads(text: str) -> Dict[str, Any]:
    try:
        return json.loads(text)
    except Exception:
        # tenta extrair o primeiro bloco {...}
        if "{" in text and "}" in text:
            start = text.find("{")
            end = text.rfind("}") + 1
            try:
                return json.loads(text[start:end])
            except Exception:
                return {}
        return {}

def call_llm_analyze(resume_text: str, requirements_json: Any) -> Dict[str, Any]:
    """
    Retorna: { score: float, summary: str, matched_skills: list[str], score_breakdown: dict }
    """
    if isinstance(requirements_json, str):
        try:
            requirements = json.loads(requirements_json or "{}")
        except Exception:
            requirements = {}
    else:
        requirements = requirements_json or {}

    prompt = _build_prompt(resume_text, requirements)

    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0.2,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": prompt},
        ],
    )

    content = resp.choices[0].message.content or "{}"
    data = _safe_json_loads(content)

    out = {
        "score": float(data.get("score", 0) or 0),
        "summary": data.get("summary", "") or "",
        "matched_skills": data.get("matched_skills", []) or [],
        "score_breakdown": data.get("score_breakdown", {}) or {},
    }
    # limitar 0..100
    out["score"] = max(0.0, min(100.0, out["score"]))
    return out
