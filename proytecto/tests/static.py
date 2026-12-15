from pathlib import Path
import yaml, os, kubernetes_validate as schema

os.chdir(Path(__file__).resolve().parents[1])
services = yaml.safe_load(open("compose.yaml"))["services"]
assert [s for s, c in services.items() if c.get("ports")] == ["web"]
assert all(p.startswith("127.0.0.1:") for p in services["web"]["ports"])
assert services["db"]["networks"] == ["storage"]
count = 0
for path in Path("infra/k8s").glob("*.yaml"):
    for obj in yaml.safe_load_all(path.read_text()):
        schema.validate(obj, "1.32.0", strict=True)
        if obj["kind"] == "Service":
            assert obj["spec"].get("type", "ClusterIP") == "ClusterIP"
        count += 1
print(
    count,
    "recursos válidos en esquema Kubernetes 1.32. Compose publica solo Caddy en loopback.",
)
