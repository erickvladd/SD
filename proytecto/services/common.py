import hashlib, secrets, os, time, json
import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, Depends, HTTPException, Response, Request
from fastapi.security import HTTPBearer
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from prometheus_client import Histogram, generate_latest, CONTENT_TYPE_LATEST
from pydantic import BaseModel, Field, ConfigDict

service = os.environ.get("SERVICE", "auth")
app = FastAPI(title="ESCOM · " + service, root_path="/api/" + service)
latency = Histogram("http_seconds", "Request time", ["service", "route", "code"])


def db():
    return psycopg.connect(
        os.environ["DATABASE_URL"], row_factory=dict_row, connect_timeout=3
    )


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def password(p, salt=None):
    salt = salt or secrets.token_hex(16)
    return (
        salt
        + ":"
        + hashlib.scrypt(
            p.encode(), salt=salt.encode(), n=32768, r=8, p=3, maxmem=67108864
        ).hex()
    )


def check(ok, code=403, msg="Sin permiso"):
    if not ok:
        raise HTTPException(code, msg)


def current(token=Depends(HTTPBearer())):
    with db() as c:
        u = c.execute(
            "SELECT name,role,digest FROM users JOIN sessions ON username=name WHERE active AND digest=%s AND expires>now()",
            (digest(token.credentials),),
        ).fetchone()
        check(u, 401, "Sesión inválida o vencida")
        return u


class Data(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


@app.exception_handler(RequestValidationError)
async def invalid(req, exc):
    return JSONResponse(
        {"detail": "Revisa " + ", ".join(str(e["loc"][-1]) for e in exc.errors())}, 422
    )


@app.middleware("http")
async def measure(request: Request, call_next):
    start = time.monotonic()
    try:
        res = await call_next(request)
    except Exception as e:
        print(json.dumps(dict(service=service, error=type(e).__name__)), flush=True)
        res = JSONResponse({"detail": "Servicio temporalmente indisponible"}, 503)
    elapsed = time.monotonic() - start
    route = getattr(request.scope.get("route"), "path", "unknown")
    latency.labels(service, route, res.status_code).observe(elapsed)
    res.headers["X-Instance"] = (
        os.getenv("INSTANCE", os.uname().nodename) if hasattr(os, "uname") else service
    )
    res.headers["Cache-Control"] = "no-store"
    print(
        json.dumps(
            dict(
                service=service,
                route=route,
                code=res.status_code,
                ms=round(elapsed * 1000, 2),
            )
        ),
        flush=True,
    )
    return res


@app.get("/live")
def live():
    return {"service": service}


@app.get("/health")
def health():
    with db() as c:
        c.execute("select 1 from users limit 1")
    return live()


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
