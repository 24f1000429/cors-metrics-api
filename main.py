import time
import uuid

from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

EMAIL = "24f1000429@ds.study.iitm.ac.in"
ALLOWED_ORIGIN = "https://dash-tgmoen.example.com"

app = FastAPI()

# --- Strict per-origin CORS policy (no wildcards) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=[ALLOWED_ORIGIN],
    allow_credentials=False,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["*"],
)


# --- Custom middleware: X-Request-ID + X-Process-Time on every response ---
class TimingAndRequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())
        start = time.perf_counter()
        response = await call_next(request)
        duration = time.perf_counter() - start
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = f"{max(duration, 0.0):.6f}"
        return response


# Added AFTER CORSMiddleware so it wraps outermost and also tags
# the short-circuited CORS preflight (OPTIONS) responses.
app.add_middleware(TimingAndRequestIDMiddleware)


@app.get("/stats")
def stats(values: str = Query(..., description="Comma-separated integers")):
    raw_parts = [p.strip() for p in values.split(",") if p.strip() != ""]

    if not raw_parts:
        raise HTTPException(status_code=400, detail="No values provided")

    try:
        nums = [int(p) for p in raw_parts]
    except ValueError:
        raise HTTPException(status_code=400, detail="All values must be integers")

    count = len(nums)
    total = sum(nums)
    minimum = min(nums)
    maximum = max(nums)
    mean = total / count

    return {
        "email": EMAIL,
        "count": count,
        "sum": total,
        "min": minimum,
        "max": maximum,
        "mean": mean,
    }


@app.get("/")
def root():
    return {"status": "ok", "service": "cors-aware-metrics-api"}
