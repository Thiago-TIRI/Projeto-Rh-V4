
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from typing import Optional
from supabase_client import get_supabase
from config import settings
from extract import extract_text_from_bytes
from llm import call_llm_analyze
from score import compute_temperature

router = APIRouter(prefix="/api", tags=["api"])

@router.post("/resumes")
async def upload_resume(
    bg: BackgroundTasks,
    file: UploadFile = File(...),
    org_id: str = Form(...),
    candidate_email: Optional[str] = Form(None),
    candidate_id: Optional[str] = Form(None),
    job_id: Optional[str] = Form(None),
):
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Arquivo vazio")
    sb = get_supabase()
    path = f"uploads/{org_id}/{file.filename}"
    sb.storage.from_(settings.SUPABASE_BUCKET).upload(path, data)

    cand = None
    if candidate_id:
        cand_q = sb.table("candidates").select("*").eq("id", candidate_id).execute().data
        cand = cand_q[0] if cand_q else None
    if not cand:
        if not candidate_email:
            candidate_email = f"{file.filename.replace('.', '_')}@example.com"
        cand = sb.table("candidates").upsert({
            "org_id": org_id,
            "email": candidate_email,
            "source": "upload_web",
        }, on_conflict="email").execute().data[0]

    res = sb.table("resumes").insert({
        "org_id": org_id,
        "candidate_id": cand["id"],
        "file_url": f"{settings.SUPABASE_BUCKET}/{path}",
        "source": "upload_web",
    }).execute().data[0]

    text = await extract_text_from_bytes(data, file.filename)
    job = None
    if job_id:
        j = sb.table("jobs").select("title,requirements_json").eq("id", job_id).execute().data
        job = j[0] if j else None
    job_title = (job or {}).get("title") or "Genérico"
    job_requirements = (job or {}).get("requirements_json") or {}

    llm_json = call_llm_analyze(text, job_title, job_requirements)
    score = compute_temperature(llm_json.get("breakdown", {}))

    sb.table("resumes").update({
        "text_extracted": text[:15000],
        "parsed_json": llm_json.get("extracted")
    }).eq("id", res["id"]).execute()

    sb.table("applications").upsert({
        "org_id": org_id,
        "job_id": job_id,
        "candidate_id": cand["id"],
        "resume_id": res["id"],
        "score": score,
        "score_breakdown": llm_json.get("breakdown"),
        "summary": llm_json.get("summary"),
        "status": "novo"
    }, on_conflict="org_id,job_id,candidate_id").execute()

    return {"ok": True, "resume_id": res["id"], "candidate_id": cand["id"], "job_id": job_id, "score": score}

@router.get("/jobs/{job_id}/matches")
async def get_matches(job_id: str, limit: int = 20):
    sb = get_supabase()
    rows = sb.table("applications").select("*").eq("job_id", job_id).order("score", desc=True).limit(limit).execute().data
    return {"job_id": job_id, "matches": rows}
