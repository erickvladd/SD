from client import *
from concurrent.futures import ThreadPoolExecutor
from collections import Counter

c = client("ana")
path = create(c)
stop = time.monotonic() + 90


def worker(i):
    counts = Counter()
    while time.monotonic() < stop:
        try:
            r = c.get(url(path))
            counts[(r.status_code, r.headers.get("x-instance"))] += 1
        except httpx.HTTPError:
            counts["error"] += 1
    return counts


with ThreadPoolExecutor(16) as pool:
    print(sum(pool.map(worker, range(16)), Counter()))
