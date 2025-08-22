
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from config import settings
from routes import router as api_router
from whatsapp import router as whatsapp_router
from whatsapp_zapi import router as zapi_router

load_dotenv()

app = FastAPI(title="Resume Platform (Python)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
app.include_router(whatsapp_router)
app.include_router(zapi_router)

@app.get("/")
def root():
    return {"ok": True, "service": "resume-platform"}

@app.get("/health")
def health():
    return {"ok": True}
