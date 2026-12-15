from common import *


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(pattern="^[a-z0-9_]{3,32}$")
    password: str = Field(min_length=10, max_length=128)


@app.post("/register", status_code=201)
def register(x: Login):
    with db() as c:
        check(
            c.execute(
                "insert into users(name,password,role) values(%s,%s,'solicitante') on conflict do nothing returning name",
                (x.name, password(x.password)),
            ).fetchone(),
            409,
            "Usuario ocupado",
        )
        return {"name": x.name}


@app.post("/login")
def login(x: Login):
    with db() as c:
        u = c.execute(
            "select * from users where name=%s and active", (x.name,)
        ).fetchone()
        check(
            u
            and secrets.compare_digest(
                password(x.password, u["password"].split(":")[0]), u["password"]
            ),
            401,
            "Datos incorrectos",
        )
        token = secrets.token_urlsafe(32)
        c.execute(
            "insert into sessions(digest,username) values(%s,%s)",
            (digest(token), x.name),
        )
        return dict(token=token, name=x.name, role=u["role"])


@app.delete("/session")
def logout(u=Depends(current)):
    with db() as c:
        c.execute("delete from sessions where digest=%s", (u["digest"],))
    return {"ok": True}


@app.get("/agents")
def agents(u=Depends(current)):
    check(u["role"] == "coordinador")
    with db() as c:
        return c.execute(
            "select name,active from users where role='agente' order by name"
        ).fetchall()


@app.patch("/agents/{name}")
def access(name: str, active: bool, u=Depends(current)):
    check(u["role"] == "coordinador")
    with db() as c:
        check(
            c.execute(
                "update users set active=%s where name=%s and role='agente' returning name",
                (active, name),
            ).fetchone(),
            404,
            "Agente inexistente",
        )
        if not active:
            c.execute("delete from sessions where username=%s", (name,))
        return dict(active=active)
