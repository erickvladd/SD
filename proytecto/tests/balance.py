import httpx, os, collections, sys, time

counts = collections.Counter()
with httpx.Client(trust_env=False) as c:
    for _ in range(20):
        r = c.get(os.getenv("BASE", "http://localhost:8080/api") + "/tickets/health")
        r.raise_for_status()
        counts[r.headers["x-instance"]] += 1
        time.sleep(0.05)
print("20 respuestas HTTP 200", dict(counts))
if len(sys.argv) > 1:
    assert len(counts) >= int(sys.argv[1])
