from client import *
import concurrent.futures as cf, math, json, sys, datetime, platform, threading
from pathlib import Path

quick = "--quick" in sys.argv
warm, duration, n = (2, 12, 2) if quick else (60, 600, 100)
uid = secrets.token_hex(4)
clients = [client("u" + uid + str(i), True) for i in range(20)]
paths = [create(c) for c in clients]
co = client("coord")
ag = client("soporte")
jobs = []
for i in range(n):
    c = clients[i % 20]
    p = create(c)
    change(co, p, "asignar", agent="soporte")
    change(ag, p, "tomar")
    jobs.append((c, p, "u" + uid + str(i % 20)))
rows = []
clock = time.monotonic


def wait(t):
    time.sleep(max(0, t - clock()))


def request(c, p, op, folio, owner=None):
    t = clock()
    code = 0
    ok = False
    try:
        r = (
            c.patch(url(p), json={"action": "resolver", "note": "Cable sustituido"})
            if op == "resolve"
            else c.get(url(p))
        )
        code = r.status_code
        ok = code == 200 and (
            any(x["folio"] == folio and x["recipient"] == owner for x in r.json())
            if op == "poll"
            else r.json()["folio"] == folio
        )
    except (httpx.HTTPError, ValueError, KeyError):
        pass
    end = clock()
    if t >= start:
        rows.append(
            dict(
                op=op,
                offset=t - start,
                folio=folio,
                code=code,
                ms=(end - t) * 1000,
                ok=ok,
            )
        )
    return ok, end


def reader(c, p):
    while clock() < start + duration:
        request(c, p, "get", p.split("/")[-1])
        time.sleep(1)


def resolve(i, c, p, name):
    wait(start + 6 * i)
    f = p.split("/")[-1]
    ok, t = request(ag, p, "resolve", f)
    if not ok:
        return
    for j in range(10):
        wait(t + j * 0.5)
        if clock() >= t + 5:
            break
        found, end = request(c, "notifications/inbox", "poll", f, name)
        if found:
            break
    rows.append(
        dict(
            op="notice",
            folio=f,
            offset=t - start,
            ms=(end - t) * 1000,
            ok=found and end - t <= 5,
        )
    )


stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
start = clock() + warm
with cf.ThreadPoolExecutor(26) as pool:
    fs = [pool.submit(reader, *x) for x in zip(clients, paths)]
    fs.extend(pool.submit(resolve, i, *j) for i, j in enumerate(jobs))
    for future in fs:
        future.result()
reads = [r for r in rows if r["op"] == "get"]
times = sorted(r["ms"] for r in reads if r["ok"])
notes = [r for r in rows if r["op"] == "notice"]
result = dict(
    startUTC=stamp,
    commit=os.getenv("REV"),
    platform=platform.system(),
    clients=20,
    warm=warm,
    seconds=duration,
    requests=len(reads),
    errors=len(reads) - len(times),
    success=100 * len(times) / len(reads),
    p95=times[math.ceil(len(times) * 0.95) - 1] if times else None,
    attempts=n,
    confirmed=len(notes),
    timely=sum(r["ok"] for r in notes),
)
print(result)
Path(uid + ".json").write_text(json.dumps(dict(summary=result, samples=rows)))
