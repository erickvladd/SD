from common import *
from threading import Thread, Event
from contextlib import asynccontextmanager


def deliver():
    with db() as c:
        c.execute(
            """WITH batch AS (
        SELECT folio FROM outbox WHERE NOT delivered ORDER BY queued LIMIT 50 FOR UPDATE SKIP LOCKED
        ), sent AS (
        UPDATE outbox SET delivered=true FROM batch WHERE outbox.folio=batch.folio RETURNING outbox.folio,recipient
        ) INSERT INTO notices(folio,recipient) SELECT * FROM sent ON CONFLICT DO NOTHING"""
        )


def consume(stop):
    while not stop.wait(0.25):
        try:
            deliver()
        except Exception as e:
            print(
                json.dumps({"service": service, "retry": type(e).__name__}), flush=True
            )
            stop.wait(1)


@asynccontextmanager
async def lifespan(app):
    stop = Event()
    thread = Thread(target=consume, args=(stop,), daemon=True)
    thread.start()
    yield
    stop.set()
    thread.join(4)


app.router.lifespan_context = lifespan


@app.get("/inbox")
def inbox(u=Depends(current)):
    with db() as c:
        return c.execute(
            "select * from notices where recipient=%s order by at desc", (u["name"],)
        ).fetchall()
