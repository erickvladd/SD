"""Crear o actualizar el laboratorio local sin usar el contexto kubectl predeterminado."""

from pathlib import Path
import os, subprocess as sp, json

os.chdir(Path(__file__).resolve().parents[1])
CLUSTER = os.environ.get("MESA_KIND_CLUSTER", "mesa")
CONTEXT = "kind-" + CLUSTER
STAGE = os.environ.get("MESA_KIND_STAGE", "all")
if STAGE not in ("db", "apps", "all"):
    raise ValueError("MESA_KIND_STAGE debe ser db, apps o all")
clusters = sp.check_output(["kind", "get", "clusters"], text=True).split()
# Existing practice clusters must be selected explicitly; never create/replace them.
if CLUSTER != "mesa" and CLUSTER not in clusters:
    raise RuntimeError(f"El cluster existente {CLUSTER!r} no esta disponible. No se creara uno nuevo.")


def run(*cmd):
    sp.run(cmd, check=True)


def k(*args):
    run("kubectl", "--context", CONTEXT, "-n", "mesa", *args)


def apply(name):
    k("apply", "-f", "infra/k8s/" + name + ".yaml")


def secret(name, data):
    manifest = dict(
        apiVersion="v1",
        kind="Secret",
        metadata=dict(name=name, namespace="mesa"),
        type="Opaque",
        stringData=data,
    )
    sp.run(
        ["kubectl", "--context", CONTEXT, "apply", "--server-side", "-f", "-"],
        input=json.dumps(manifest).encode(),
        check=True,
    )


def ready(name):
    k("rollout", "status", "deploy/" + name, "--timeout=240s")


# Second stage: use the existing PostgreSQL and completed migration only.
# Do NOT recreate Secrets, migrate Job, PVC, deployment/db, or other namespaces.
if STAGE == "apps":
    if CLUSTER != "p5":
        raise RuntimeError("La etapa apps requiere elegir explicitamente el cluster p5.")
    k("rollout", "status", "deployment/db", "--timeout=60s")
    k("wait", "--for=condition=complete", "job/migrate", "--timeout=60s")
    print("Preparando APIs, interfaz y Prometheus SIN reiniciar PostgreSQL.", flush=True)
    apply("apps")
    for name in ("auth", "tickets", "notifications", "web", "prometheus"):
        ready(name)
    k("get", "deploy,pods,svc,pvc")
    print("Etapa apps terminada. HPA/Metrics Server se probaran por separado.", flush=True)
    raise SystemExit(0)

env = dict(s.split("=", 1) for s in Path(".env").read_text().splitlines() if "=" in s)
assert all(
    env.get(line.split("=")[0])
    for line in Path(".env.example").read_text().splitlines()
)
if CLUSTER not in clusters:
    run("kind", "create", "cluster", "--name", CLUSTER)
if os.environ.get("MESA_USE_PRELOADED_IMAGES") == "1":
    print("Se reutilizaran las imagenes previamente cargadas en Kind.", flush=True)
else:
    for image, file in [
        ("mesa-api:local", "Dockerfile"),
        ("mesa-web:local", "infra/web.Dockerfile"),
    ]:
        run("docker", "build", "-t", image, "-f", file, ".")
        run("kind", "load", "docker-image", image, "--name", CLUSTER)
if not sp.check_output(
    ["kubectl", "--context", CONTEXT, "get", "ns", "mesa", "--ignore-not-found"]
):
    k("create", "namespace", "mesa")
apply("network")
env.pop("REPLICA_PASSWORD", None)
secret("database", {"POSTGRES_PASSWORD": env["POSTGRES_PASSWORD"]})
secret(
    "migration",
    {
        **env,
        "DATABASE_URL": "postgresql://postgres:"
        + env["POSTGRES_PASSWORD"]
        + "@db/postgres",
    },
)
for s in ["auth", "tickets", "notifications"]:
    secret(
        s,
        {
            "DATABASE_URL": "postgresql://"
            + s
            + ":"
            + env[s.upper() + "_PASSWORD"]
            + "@db/postgres"
        },
    )
apply("db")
ready("db")
k("delete", "job", "migrate", "--ignore-not-found")
apply("migrate")
k("wait", "--for=condition=complete", "job/migrate", "--timeout=180s")
if STAGE == "db":
    print("Etapa DB terminada: PostgreSQL, PVC y Job migrate. APIs no desplegadas.", flush=True)
    k("get", "pods,job,svc,pvc")
    raise SystemExit(0)
apply("apps")
for name in ["auth", "tickets", "notifications", "web", "prometheus"]:
    k("rollout", "restart", "deployment/" + name)
    ready(name)
apply("hpa")
k("get", "pods,svc,pvc,hpa")
