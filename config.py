
import os
from typing import List

def _split_csv(value: str | None) -> List[str]:
    if not value:
        return ["*"]
    return [v.strip() for v in value.split(",") if v.strip()]

class Settings:
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
    SUPABASE_BUCKET: str = os.getenv("SUPABASE_BUCKET", "resumes")

    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    EMBEDDINGS_MODEL: str = os.getenv("EMBEDDINGS_MODEL", "text-embedding-3-large")

    UNSTRUCTURED_URL: str | None = os.getenv("UNSTRUCTURED_URL")
    UNSTRUCTURED_API_KEY: str | None = os.getenv("UNSTRUCTURED_API_KEY")

    WHATSAPP_TOKEN: str | None = os.getenv("WHATSAPP_TOKEN")
    WHATSAPP_PHONE_NUMBER_ID: str | None = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
    WEBHOOK_VERIFY_TOKEN: str | None = os.getenv("WEBHOOK_VERIFY_TOKEN")

    ZAPI_BASE_URL: str | None = os.getenv("ZAPI_BASE_URL")
    ZAPI_INSTANCE_ID: str | None = os.getenv("ZAPI_INSTANCE_ID")
    ZAPI_TOKEN: str | None = os.getenv("ZAPI_TOKEN")

    ALLOW_ORIGINS: List[str] = _split_csv(os.getenv("ALLOW_ORIGINS", "*"))

settings = Settings()
