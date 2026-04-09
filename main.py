import os
import httpx
from fastapi import FastAPI, Request, Response

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/webhook/telegram")
async def telegram_webhook(request: Request):
    tunnel_url = os.environ.get("TUNNEL_URL", "").rstrip("/")
    if not tunnel_url:
        return Response(content="TUNNEL_URL not configured", status_code=503)

    body = await request.body()
    headers = {k: v for k, v in request.headers.items()
               if k.lower() not in ("host", "content-length", "transfer-encoding")}

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{tunnel_url}/webhook/telegram",
            content=body,
            headers=headers,
        )

    return Response(
        content=resp.content,
        status_code=resp.status_code,
        media_type=resp.headers.get("content-type", "application/json"),
    )
