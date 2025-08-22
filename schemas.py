
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional

class JobRequirements(BaseModel):
    must_have: List[str] = Field(default_factory=list)
    nice_to_have: List[str] = Field(default_factory=list)
    seniority: str | None = None
    location_mode: str | None = None
    languages: List[str] = Field(default_factory=list)
    education_required: str | None = None
    years_min: int | None = None

class LLMExtracted(BaseModel):
    full_name: Optional[str] = None
    emails: List[str] = Field(default_factory=list)
    phones: List[str] = Field(default_factory=list)
    links: Dict[str, object] = Field(default_factory=dict)
    skills: Dict[str, List[str]] = Field(default_factory=dict)
    experience_years_total: Optional[float] = None
    experience_by_skill: Dict[str, float] = Field(default_factory=dict)
    education: List[str] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    languages: Dict[str, str] = Field(default_factory=dict)

class LLMBreakdown(BaseModel):
    must_have: Dict[str, object] = Field(default_factory=dict)
    nice_to_have: Dict[str, object] = Field(default_factory=dict)
    seniority: Dict[str, object] = Field(default_factory=dict)
    localizacao_idioma: Dict[str, object] = Field(default_factory=dict)
    anos_experiencia: Dict[str, object] = Field(default_factory=dict)
    formacao: Dict[str, object] = Field(default_factory=dict)
    outros: Dict[str, object] = Field(default_factory=dict)

class LLMResult(BaseModel):
    summary: str
    extracted: LLMExtracted
    breakdown: LLMBreakdown
    temperatura_final: float

class UploadResumeResponse(BaseModel):
    ok: bool
    resume_id: str | None = None
    candidate_id: str | None = None
    job_id: str | None = None
    score: int | None = None
