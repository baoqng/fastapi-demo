# bloom-deps: fastapi==0.100.* uvicorn==0.23.* httpx==0.24.*

from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
async def health():
    return {"status": "ok"}