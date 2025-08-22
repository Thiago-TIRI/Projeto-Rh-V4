
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks
from config import settings
from supabase_client import get_supabase
import httpx, hashlib, time

router = APIRouter(prefix="/api/webhooks/whatsapp", tags=["whatsapp-official"])

@router.get("")
async def verify(mode: str | None = None, challenge: str | None = None, token: str | None = None, hub_mode: str | None = None, hub_challenge: str | None = None, hub_verify_token: str | None = None):
    if (hub_mode or mode) == "subscribe" and (hub_verify_token or token) == settings.WEBHOOK_VERIFY_TOKEN:
        return int(hub_challenge or challenge or 0)
    raise HTTPException(status_code=403, detail="Verification failed")

@router.post("")
async def receive(req: Request, bg: BackgroundTasks):
    if not settings.WHATSAPP_TOKEN:
        raise HTTPException(status_code=400, detail="WHATSAPP_TOKEN não configurado")
    body = await req.json()
    entries = body.get("entry", [])
    for entry in entries:
        for change in entry.get("changes", []):
            value = change.get("value", {})
            messages = value.get("messages", [])
            for msg in messages:
                if msg.get("type") in ("document", "image"):
                    media_id = (msg.get("document") or msg.get("image") or {}).get("id")
                    from_wa = msg.get("from")
                    bg.add_task(process_media_message, media_id, from_wa)
    return {"ok": True}

async def process_media_message(media_id: str, from_wa: str | None):
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.get(f"https://graph.facebook.com/v20.0/{media_id}",
                             headers={"Authorization": f"Bearer {settings.WHATSAPP_TOKEN}"})
        r.raise_for_status()
        url = r.json().get("url")
        r2 = await client.get(url, headers={"Authorization": f"Bearer {settings.WHATSAPP_TOKEN}"})
        r2.raise_for_status()
        data = r2.content

    file_hash = hashlib.sha256(data).hexdigest()[:40]
    ext = ".pdf"
    path = f"{from_wa or 'wa'}/{int(time.time())}_{file_hash}{ext}"

    sb = get_supabase()
    bucket = settings.SUPABASE_BUCKET
    sb.storage.from_(bucket).upload(file=path, file_content=data)

    cand = sb.table("candidates").upsert({
        "phone": from_wa,
        "source": "whatsapp"
    }, on_conflict="phone").execute().data[0]

    res = sb.table("resumes").insert({
        "org_id": cand.get("org_id"),
        "candidate_id": cand["id"],
        "file_url": f"{bucket}/{path}",
        "file_hash": file_hash,
        "source": "whatsapp"
    }).execute().data[0]
