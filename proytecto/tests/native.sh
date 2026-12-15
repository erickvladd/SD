#!/usr/bin/env bash
# Banco de pruebas efímero Linux. Ejecutar sin root y sin otros servicios en estos puertos.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
work=$(mktemp -d)
export XDG_DATA_HOME="$work/certs" XDG_CONFIG_HOME="$work/settings"
export AUTH_URL=http://127.0.0.1:8101 TICKETS_URL=http://127.0.0.1:8102 NOTIFICATIONS_URL=http://127.0.0.1:8103
export BASE=http://127.0.0.1:8080/api
export DATABASE_URL=postgresql://postgres@127.0.0.1:55432/postgres
for key in DEMO AUTH TICKETS NOTIFICATIONS REPLICA; do export "${key}_PASSWORD=$(openssl rand -hex 20)"; done
cleanup(){
  for id in $(jobs -pr); do kill "$id" 2>/dev/null || true; done
  for dir in replica primary; do
    if [ -s "$work/$dir/postmaster.pid" ]; then pg_ctl -D "$work/$dir" stop || true; fi
  done
  echo "Logs temporales privados en $work"
}
trap cleanup EXIT
# Solo localhost, datos ficticios en un equipo aislado.
initdb -D "$work/primary" -U postgres -A trust >/dev/null
echo "unix_socket_directories = ''" >> "$work/primary/postgresql.conf"
pg_ctl -D "$work/primary" -l "$work/db.log" -o "-p 55432" start
python services/init.py
start(){
  local key=${1^^}_PASSWORD
  SERVICE="$1" INSTANCE="api-$2" DATABASE_URL="postgresql://$1:${!key}@127.0.0.1:55432/postgres" python -m uvicorn "$1:app" --app-dir services --port "$2" --no-access-log >>"$work/$2.log" 2>&1 &
  pid=$!
  curl -fsS --retry 10 --retry-connrefused --retry-delay 1 "http://127.0.0.1:$2/health"
}
start auth 8101
start tickets 8102
start notifications 8103
notice=$pid
echo
if [ "${1:-}" = direct ]; then
  REV=$(git rev-parse HEAD) python tests/load.py
  exit
fi
start tickets 8104
alt=$pid
export AUTH_UP=127.0.0.1:8101 TICKET_UP="127.0.0.1:8102 127.0.0.1:8104" NOTICE_UP=127.0.0.1:8103 WEB_ROOT=frontend
unset AUTH_URL NOTIFICATIONS_URL TICKETS_URL
# Limitar ambos listeners al equipo local durante la prueba.
sed '/^:8080 {/a\    bind 127.0.0.1
/^https:\/\/localhost:8443 {/a\    bind 127.0.0.1
' infra/Caddyfile > "$work/Caddyfile"
caddy run --config "$work/Caddyfile" >"$work/web.log" 2>&1 &
sleep 2
echo
for name in auth tickets notifications; do
  curl -fsS "http://127.0.0.1:8080/api/$name/openapi.json" | python -c 'import json,sys; d=json.load(sys.stdin); print(d["servers"],list(d["paths"]))'
done
curl -fsS --cacert "$XDG_DATA_HOME/caddy/pki/authorities/local/root.crt" https://localhost:8443/api/auth/health
echo
python tests/integration.py | tee "$work/flow"
python tests/web.py
python tests/balance.py 2
kill "$alt"
sleep 3
python tests/balance.py 1
kill "$notice"
sleep 1
f=$(python tests/outage.py)
psql "$DATABASE_URL" -c "select folio,delivered from outbox where folio='$f'"
start notifications 8103
python tests/outage.py "$f"
pg_ctl -D "$work/primary" restart -l "$work/db.log" -o "-p 55432"
python tests/integration.py "$(tail -1 "$work/flow")"
pg_basebackup -D "$work/replica" -X stream -R -h 127.0.0.1 -p 55432 -U replicator -c fast
pg_ctl -D "$work/replica" -o "-p 55433" -l "$work/recovery.log" start
python tests/integration.py
sleep 2
psql "$DATABASE_URL" -c 'select state,sync_state from pg_stat_replication'
for port in 55432 55433; do
  psql -X -Atq -h 127.0.0.1 -p "$port" -U postgres -v ON_ERROR_STOP=1 -f infra/check.sql |tee "$work/$port.txt"
done
diff <(sed -n '6,8p' "$work/55432.txt") <(sed -n '6,8p' "$work/55433.txt")
echo 'Comparación de las tres sumas de control correcta.'
