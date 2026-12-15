import os, time, httpx, secrets

base = os.getenv("BASE", "http://localhost:8080/api")
pwd = os.environ["DEMO_PASSWORD"]


def client(name, new=False):
    c = httpx.Client(timeout=5, trust_env=False)
    data = dict(name=name, password=pwd)
    if new:
        call(c, "post", "auth/register", data, 201)
    token = call(c, "post", "auth/login", data)["token"]
    c.headers["Authorization"] = "Bearer " + token
    return c


def url(path):
    service, route = path.split("/", 1)
    return os.getenv(service.upper() + "_URL", base + "/" + service) + "/" + route


def call(c, m, path, data=None, code=200):
    r = c.request(m, url(path), json=data)
    assert r.status_code == code, (path, r.status_code, r.text[:120])
    return r.json()


def create(c):
    return (
        "tickets/cases/"
        + call(
            c,
            "post",
            "tickets/cases",
            dict(
                title="Sin internet",
                description="La computadora 7 perdió conexión",
                location="Laboratorio 3",
            ),
            201,
        )["folio"]
    )


def change(c, path, a, code=200, **kw):
    return call(c, "patch", path, dict(action=a, **kw), code)
