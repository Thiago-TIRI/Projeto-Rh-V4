
import json
from typing import Any, Dict
from openai import OpenAI
from config import settings

SYSTEM_PROMPT = """Você é um analista de recrutamento. Compare currículos com a vaga informada e retorne APENAS um JSON válido segundo o schema."""

USER_PROMPT_TEMPLATE = """VAGA
Título: {job_title}
Requisitos (JSON): {job_requirements}

CURRÍCULO (texto extraído)
"""
{resume_text}
"""

TAREFAS
1) Resuma o perfil em 5–8 linhas (experiência, senioridade, tecnologias-chave, idiomas, disponibilidade/localização).
2) Extraia campos estruturados: nome, emails, telefones, links (LinkedIn/GitHub/portfólio), anos de experiência total e por skill, formação, certificações, idiomas.
3) Calcule aderência por critério (0–100) com justificativa curta: must_have, nice_to_have, seniority, localização/idioma, anos de experiência, formação obrigatória, outros.
4) Gere temperatura_final (0–100).
Retorne **apenas** o JSON.
"""

def call_llm_analyze(resume_text: str, job_title: str, job_requirements: Dict[str, Any]) -> Dict[str, Any]:
    if not settings.OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY não configurado.")
    client = OpenAI(api_key=settings.OPENAI_API_KEY)

    user_prompt = USER_PROMPT_TEMPLATE.format(
        job_title=job_title or "Genérico",
        job_requirements=json.dumps(job_requirements or {}, ensure_ascii=False),
        resume_text=resume_text[:15000],
    )

    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content
    try:
        data = json.loads(content)
    except Exception as e:
        start = content.find("{"); end = content.rfind("}")
        if start >= 0 and end > start:
            data = json.loads(content[start:end+1])
        else:
            raise RuntimeError(f"Falha ao parsear JSON do LLM: {e}. Conteúdo: {content[:400]}")
    return data
