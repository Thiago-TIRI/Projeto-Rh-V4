
import io
import json
from typing import Optional
import httpx
from PyPDF2 import PdfReader
from config import settings

async def extract_text_from_bytes(data: bytes, filename: str | None = None) -> str:
    if settings.UNSTRUCTURED_URL:
        headers = {}
        if settings.UNSTRUCTURED_API_KEY:
            headers["unstructured-api-key"] = settings.UNSTRUCTURED_API_KEY
        try:
            files = {"files": (filename or "file", data)}
            async with httpx.AsyncClient(timeout=120) as client:
                r = await client.post(f"{settings.UNSTRUCTURED_URL}/general/v0/general?strategy=hi_res",
                                      headers=headers, files=files)
                if r.status_code >= 400:
                    r = await client.post(f"{settings.UNSTRUCTURED_URL}/general", headers=headers, files=files)
                if r.status_code >= 400 and "/api/v1" not in (settings.UNSTRUCTURED_URL or ""):
                    base = settings.UNSTRUCTURED_URL.rstrip('/')
                    r = await client.post(f"{base}/api/v1/general", headers=headers, files=files)
                r.raise_for_status()
                payload = r.json()
                if isinstance(payload, list):
                    return "\n".join([el.get("text", "") for el in payload])
                if isinstance(payload, dict):
                    return payload.get("text", json.dumps(payload, ensure_ascii=False))
        except Exception:
            pass

    try:
        reader = PdfReader(io.BytesIO(data))
        text = []
        for page in reader.pages:
            text.append(page.extract_text() or "")
        return "\n".join(text).strip()
    except Exception:
        return data.decode("utf-8", errors="ignore")[:15000]
