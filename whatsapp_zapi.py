
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks
from config import settings
from supabase_client import get_supabase
from extract import extract_text_from_bytes
from llm import call_llm_analyze
from score import compute_temperature
import httpx, hashlib, time, os

router = APIRouter(prefix="/api/webhooks/zapi", tags=["whatsapp-zapi"])

@router.get("")
async def verify(token: str | None = None):
    if settings.WEBHOOK_VERIFY_TOKEN and token == settings.WEBHOOK_VERIFY_TOKEN:
        return {"ok": True}
    return {"ok": True}

@router.post("")
async def receive(req: Request, bg: BackgroundTasks):
    body = await req.json()
    messages = body.get("messages") or body.get("data") or [body]
    if not isinstance(messages, list):
        messages = [messages]

    for msg in messages:
        mtype = (msg.get("type") or msg.get("messageType") or "").lower()
        sender = msg.get("from") or msg.get("phone") or msg.get("chatId")
        file_url = msg.get("fileUrl") or msg.get("url")
        caption = msg.get("caption") or msg.get("body") or ""
        text_only = mtype in ("text",) or (not file_url and msg.get("body"))

        if file_url or mtype in ("document","image","video","audio","ptt","sticker"):
            data = await _download_file(file_url)
            await _persist_and_process(sender, data, file_url or "file.bin")
        elif text_only and "curriculo" in caption.lower():
            await _persist_text_resume(sender, caption)
    return {"ok": True}

async def _download_file(url: str | None) -> bytes:
    if not url:
        return b""
    async with httpx.AsyncClient(timeout=120) as client:
        headers = {}
        if settings.ZAPI_TOKEN:
            headers["Authorization"] = f"Bearer {settings.ZAPI_TOKEN}"
        r = await client.get(url, headers=headers)
        r.raise_for_status()
        return r.content

async def _persist_and_process(sender: str | None, data: bytes, filename_hint: str):
    sb = get_supabase()
    bucket = settings.SUPABASE_BUCKET

    file_hash = hashlib.sha256(data).hexdigest()[:40]
    ext = ".pdf" if filename_hint.lower().endswith(".pdf") else os.path.splitext(filename_hint)[1] or ".bin"
    path = f"{(sender or 'wa')}/{int(time.time())}_{file_hash}{ext}"

    sb.storage.from_(bucket).upload(path, data)

    cand = sb.table("candidates").upsert({
        "phone": sender,
        "source": "whatsapp_zapi"
    }, on_conflict="phone").execute().data[0]

    res = sb.table("resumes").insert({
        "org_id": cand.get("org_id"),
        "candidate_id": cand["id"],
        "file_url": f"{bucket}/{path}",
        "file_hash": file_hash,
        "source": "whatsapp_zapi"
    }).execute().data[0]

    text = await extract_text_from_bytes(data, filename_hint)
    llm_json = call_llm_analyze(text, "Genérico", {})
    score = compute_temperature(llm_json.get("breakdown", {}))

    sb.table("resumes").update({
        "text_extracted": text[:15000],
        "parsed_json": llm_json.get("extracted")
    }).eq("id", res["id"]).execute()

    sb.table("applications").upsert({
        "org_id": cand.get("org_id"),
        "job_id": None,
        "candidate_id": cand["id"],
        "resume_id": res["id"],
        "score": score,
        "score_breakdown": llm_json.get("breakdown"),
        "summary": llm_json.get("summary"),
        "status": "novo"
    }, on_conflict="org_id,job_id,candidate_id").execute()

async def _persist_text_resume(sender: str | None, text: str):
    sb = get_supabase()
    bucket = settings.SUPABASE_BUCKET

    cand = sb.table("candidates").upsert({
        "phone": sender,
        "source": "whatsapp_zapi"
    }, on_conflict="phone").execute().data[0]

    llm_json = call_llm_analyze(text, "Genérico", {})
    score = compute_temperature(llm_json.get("breakdown", {}))

    res = sb.table("resumes").insert({
        "org_id": cand.get("org_id"),
        "candidate_id": cand["id"],
        "file_url": f"{bucket}/text/{int(time.time())}.txt",
        "text_extracted": text[:15000],
        "parsed_json": llm_json.get("extracted"),
        "source": "whatsapp_zapi"
    }).execute().data[0]

    sb.table("applications").upsert({
        "org_id": cand.get("org_id"),
        "job_id": None,
        "candidate_id": cand["id"],
        "resume_id": res["id"],
        "score": score,
        "score_breakdown": llm_json.get("breakdown"),
        "summary": llm_json.get("summary"),
        "status": "novo"
    }, on_conflict="org_id,job_id,candidate_id").execute()
