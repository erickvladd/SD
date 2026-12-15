from common import *
from typing import Literal


class Ticket(Data):
    title: str = Field(min_length=3, max_length=100, examples=["Sin conexión"])
    location: str = Field(min_length=2, max_length=80, examples=["Lab 4"])
    description: str = Field(min_length=5, max_length=2000)


class Change(Data):
    action: Literal["asignar", "tomar", "avance", "resolver"]
    agent: str | None = None
    note: str = Field(default="", max_length=2000)


def event(c, t, u, prev, note):
    c.execute(
        "insert into history(folio,actor,previous,status,agent,note) values(%s,%s,%s,%s,%s,%s)",
        (t["folio"], u["name"], prev, t["status"], t["agent"], note),
    )


def find(c, folio, u, lock=False):
    t = c.execute(
        "select * from tickets where folio=%s" + (" for update" if lock else ""),
        (folio,),
    ).fetchone()
    check(
        t
        and (
            u["role"] == "coordinador"
            or (t["owner"] if u["role"] == "solicitante" else t["agent"]) == u["name"]
        ),
        404,
        "Folio no disponible",
    )
    return t


@app.post("/cases", status_code=201)
def create(x: Ticket, u=Depends(current)):
    check(u["role"] == "solicitante")
    with db() as c:
        t = c.execute(
            "insert into tickets(folio,owner,title,location,description) values(%s,%s,%s,%s,%s) returning *",
            (
                "ES-" + secrets.token_hex(6).upper(),
                u["name"],
                x.title,
                x.location,
                x.description,
            ),
        ).fetchone()
        event(c, t, u, None, "Reporte recibido")
        return t


@app.get("/cases")
def cases(u=Depends(current)):
    with db() as c:
        return c.execute(
            "select * from tickets where %s='coordinador' or owner=%s or agent=%s order by created desc",
            (u["role"], u["name"], u["name"]),
        ).fetchall()


@app.get("/cases/{folio}")
def detail(folio: str, u=Depends(current)):
    with db() as c:
        t = find(c, folio, u)
        t["history"] = c.execute(
            "select * from history where folio=%s order by id", (folio,)
        ).fetchall()
        return t


@app.patch("/cases/{folio}")
def transition(folio: str, x: Change, u=Depends(current)):
    check(u["role"] == ("coordinador" if x.action == "asignar" else "agente"))
    with db() as c:
        t = find(c, folio, u, True)
        prev = t["status"]
        check(prev != "Resuelto", 409, "Caso cerrado")
        agent = t["agent"]
        if x.action == "asignar":
            check(
                c.execute(
                    "select name from users where role='agente' and active and name=%s",
                    (x.agent,),
                ).fetchone(),
                422,
                "Agente inválido",
            )
            check(x.agent != agent, 409, "Ya asignado")
            agent = x.agent
            status = "Asignado"
        elif x.action == "tomar":
            check(prev == "Asignado", 409, "Ya iniciado")
            status = "En atención"
        else:
            check(prev == "En atención", 409, "Primero toma el caso")
            check(len(x.note) >= 5, 422, "Escribe al menos 5 caracteres")
            status = "Resuelto" if x.action == "resolver" else prev
        solution = x.note if status == "Resuelto" else None
        t = c.execute(
            "update tickets set agent=%s,status=%s,solution=%s where folio=%s returning *",
            (agent, status, solution, folio),
        ).fetchone()
        event(c, t, u, prev, x.note or x.action.capitalize())
        if solution:
            c.execute(
                "insert into outbox(folio,recipient) values(%s,%s)", (folio, t["owner"])
            )
        return t
