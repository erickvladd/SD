from common import *
from pathlib import Path
from psycopg import sql

with db() as c:
    c.execute("select pg_advisory_xact_lock(771)")
    c.execute("create table if not exists versions(file text primary key)")
    for f in sorted((Path(__file__).resolve().parents[1] / "database").glob("*.sql")):
        if c.execute(
            "insert into versions values(%s) on conflict do nothing returning file",
            (f.name,),
        ).fetchone():
            c.execute(f.read_text())
    for name, role in zip(
        ["ana", "luis", "soporte", "redes", "coord"],
        ["solicitante"] * 2 + ["agente"] * 2 + ["coordinador"],
    ):
        c.execute(
            "insert into users(name,password,role) values(%s,%s,%s) on conflict do nothing",
            (name, password(os.environ["DEMO_PASSWORD"]), role),
        )
    for role, grants in {
        "auth": ["select,insert,update on users", "select,insert,delete on sessions"],
        "tickets": [
            "select(name,role,active) on users",
            "select on sessions",
            "select,insert,update on tickets",
            "select,insert on history",
            "usage on sequence history_id_seq",
            "insert on outbox",
        ],
        "notifications": [
            "select(name,role,active) on users",
            "select on sessions",
            "select,update on outbox",
            "insert,select on notices",
        ],
    }.items():
        if not c.execute("select 1 from pg_roles where rolname=%s", (role,)).fetchone():
            c.execute(sql.SQL("create role {} login").format(sql.Identifier(role)))
        c.execute(
            sql.SQL("alter role {} password {}").format(
                sql.Identifier(role),
                sql.Literal(os.environ[role.upper() + "_PASSWORD"]),
            )
        )
        for g in grants:
            c.execute(sql.SQL("grant " + g + " to {}").format(sql.Identifier(role)))
    if os.getenv("REPLICA_PASSWORD"):
        if not c.execute(
            "select 1 from pg_roles where rolname='replicator'"
        ).fetchone():
            c.execute("create role replicator login replication")
        c.execute(
            sql.SQL("alter role replicator password {}").format(
                sql.Literal(os.environ["REPLICA_PASSWORD"])
            )
        )
