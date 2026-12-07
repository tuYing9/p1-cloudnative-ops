import os, time, json
from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse

APP_ENV = os.getenv("APP_ENV", "dev")
APP_VERSION = os.getenv("APP_VERSION", "dev")
START_TS = time.time()

app = FastAPI(title="p1-ops-api")


@app.get("/healthz")
def healthz():
    return {"status": "ok", "env": APP_ENV, "version": APP_VERSION}


@app.get("/readyz")
def readyz():
    return {"status": "ready"}


@app.get("/metrics", response_class=PlainTextResponse)
def metrics():
    uptime = time.time() - START_TS
    return (
        "# HELP opsapi_uptime_seconds Uptime in seconds\n"
        "# TYPE opsapi_uptime_seconds gauge\n"
        f"opsapi_uptime_seconds {uptime:.1f}\n"
        "# HELP opsapi_info Build info\n"
        "# TYPE opsapi_info gauge\n"
        f'opsapi_info{{env="{APP_ENV}",version="{APP_VERSION}"}} 1\n'
    )


@app.post("/alert")
async def alert(request: Request):
    """接收 Alertmanager 的告警，打印到 stdout，可被日志系统采集。"""
    payload = await request.json()
    print(json.dumps({"ts": time.time(), "alert": payload}, ensure_ascii=False), flush=True)
    return {"received": True}

