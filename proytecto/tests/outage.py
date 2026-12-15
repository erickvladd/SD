from client import *
import sys

a = client("ana")
if len(sys.argv) == 1:
    path = create(a)
    change(client("coord"), path, "asignar", agent="soporte")
    ag = client("soporte")
    change(ag, path, "tomar")
    change(ag, path, "resolver", note="Recuperación sin consumidor")
    print(path.split("/")[-1])
else:
    f = sys.argv[1]
    for _ in range(20):
        try:
            if sum(n["folio"] == f for n in call(a, "get", "notifications/inbox")) == 1:
                break
        except (AssertionError, httpx.HTTPError):
            pass
        time.sleep(0.5)
    else:
        raise AssertionError("No se entregó el aviso")
    print("OK · aviso recuperado", f)
