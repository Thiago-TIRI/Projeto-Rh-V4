
# Resume Platform — Python (FastAPI) — Root Layout

Esta versão foi ajustada para rodar com os arquivos **na raiz do repositório** (sem pasta `app/`).  
O Dockerfile chama `uvicorn main:app` e os imports são absolutos.

## Rodar local
1. `pip install -r requirements.txt`
2. copie `.env.example` para `.env` e preencha variáveis
3. `uvicorn main:app --reload --port 8000`

Rotas:
- `GET /` e `GET /health`
- `POST /api/resumes`
- `POST /api/webhooks/whatsapp` (opcional oficial)
- `POST /api/webhooks/zapi` (opcional Z-API)
- `GET /api/jobs/{job_id}/matches`
