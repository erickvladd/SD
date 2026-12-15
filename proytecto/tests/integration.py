from client import *
import sys, concurrent.futures as cf

a = client("ana")
if len(sys.argv) > 1:
    t = call(a, "get", "tickets/cases/" + sys.argv[1])
    assert t["status"] == "Resuelto" and t["solution"] == "Se cambió el cable"
    print("Persistencia verificada", t["folio"])
    exit()
b = client("luis")
co = client("coord")
ag = client("soporte")
other = client("redes")
anon = httpx.Client(trust_env=False)
call(anon, "get", "tickets/cases", code=401)
call(anon, "post", "auth/login", dict(name="ana", password=secrets.token_hex(20)), 401)
call(
    anon,
    "post",
    "auth/register",
    dict(name="extra", password=pwd, role="coordinador"),
    422,
)
call(a, "post", "tickets/cases", {}, 422)
p = create(a)
f = p.split("/")[-1]
assert create(a) != p
call(b, "get", p, code=404)
call(ag, "get", "auth/agents", code=403)
change(ag, p, "asignar", 403, agent="soporte")
change(co, p, "asignar", agent="redes")
change(co, p, "asignar", agent="soporte")
call(other, "get", p, code=404)
change(ag, p, "resolver", 409, note="Antes de tomar")
change(ag, p, "tomar")
change(ag, p, "avance", note="Revisando conector")
with cf.ThreadPoolExecutor(2) as pool:
    codes = list(
        pool.map(
            lambda _: ag.patch(
                url(p), json=dict(action="resolver", note="Se cambió el cable")
            ).status_code,
            range(2),
        )
    )
assert sorted(codes) == [200, 409]
t = call(a, "get", p)
assert len(t["history"]) == 6 and t["status"] == "Resuelto"
assert t["history"][-1]["previous"] == "En atención"
for _ in range(20):
    ns = call(a, "get", "notifications/inbox")
    if any(x["folio"] == f for x in ns):
        break
    time.sleep(0.25)
assert sum(x["folio"] == f for x in ns) == 1
assert all(x["folio"] != f for x in call(b, "get", "notifications/inbox"))
call(b, "delete", "auth/session")
call(b, "get", "tickets/cases", code=401)
print(
    "OK · autenticación, permisos, validación, folios, reasignación, historial, carrera de cierre, aviso único y sesión"
)
print(f)
