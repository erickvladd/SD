"""Recalcular indicadores sobre JSON original o su copia comprimida."""

import gzip, json, sys, math
from collections import Counter

file = sys.argv[1]
data = json.load((gzip.open if file.endswith(".gz") else open)(file, "rt"))
rows = data["samples"]
s = data["summary"]
reads = [r for r in rows if r["op"] == "get"]
times = sorted(r["ms"] for r in reads if r["ok"])
notices = [r for r in rows if r["op"] == "notice"]
assert len(notices) == len({r["folio"] for r in notices})
assert len({r["folio"] for r in reads}) == s["clients"]
assert len(reads) == s["requests"] and len(times) == len(reads) - s["errors"]
assert math.isclose(s["p95"], times[math.ceil(0.95 * len(times)) - 1])
assert s["timely"] == sum(x["ok"] and x["ms"] <= 5000 for x in notices)
assert len(notices) == sum(x["ok"] for x in rows if x["op"] == "resolve")
assert all(0 <= r["offset"] < s["seconds"] for r in reads)
print(s)
print(Counter(r["op"] for r in rows))
print(
    "SLO 1",
    s["p95"] <= 500,
    "SLO 2",
    len(times) / len(reads) >= 0.99,
    "SLO 3",
    s["timely"] >= 99 if len(notices) == 100 else "muestra incompleta",
)
