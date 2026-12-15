# Ejecución y evidencias

## Windows · con el sistema iniciado

En una segunda terminal PowerShell desde la raíz crea un entorno aislado una vez. Evita subirlo al repositorio. Usa la misma .env que en el despliegue.

~~~powershell
py -3.12 -m venv .venv
$env:Path = "$PWD\.venv\Scripts;" + $env:Path
python -m pip install -r requirements.txt
python -m pip install playwright pyyaml kubernetes-validate
python -m playwright install chromium
$env:DEMO_PASSWORD = ((Get-Content .env | Select-String '^DEMO_PASSWORD=').Line -split '=',2)[1]
$env:BASE = 'http://127.0.0.1:8080/api'
$env:REV = git rev-parse HEAD
python tests/static.py
python tests/integration.py
python tests/web.py
python tests/load.py --quick
python tests/load.py
~~~

El modo rápido usa dos segundos de calentamiento, 12 medidos y dos resoluciones. La corrida completa crea 20 cuentas, 20 folios de lectura y 100 casos distintos ya en atención. Cada cliente espera un segundo después de recibir el cuerpo. Se excluyen 60 segundos y se miden 600. Se lanza un cierre cada seis segundos y se sondea inmediatamente y después cada 500 ms por hasta cinco segundos. No confundir los sondeos con las lecturas. El JSON usa offset respecto al inicio medido. Identifica al solicitante de manera indirecta mediante el folio ficticio. Los HTTP 200 sin folio correcto se cuentan como fallos. El p95 usa el elemento de rango techo(0.95 N) entre aciertos. Si hay menos de 100 cierres confirmados repite la corrida. Los tiempos de espera HTTPX se aplican por fase de E/S, no como cancelación global.

## Fallas en Compose

~~~powershell
python tests/balance.py 2
docker compose stop alternate
Start-Sleep 4
python tests/balance.py 1
docker compose start alternate
docker compose stop notifications
$f = python tests/outage.py
docker compose exec db psql -U postgres -c "SELECT folio,delivered FROM outbox WHERE NOT delivered"
docker compose start notifications
python tests/outage.py $f
$caso = (python tests/integration.py | Select-Object -Last 1)
docker compose restart db
Start-Sleep 8
python tests/integration.py $caso
docker compose ps
docker compose logs --tail 20 tickets notifications
~~~

Comprueba que solo web publica puertos. Una instancia caída puede producir errores durante la detección. El test de 20 solicitudes empieza después de esperar. Para F3 desde Git Bash ejecuta bash infra/replica.sh con el primario sano. El script habilita la regla de replicación solo en redes conectadas y lanza el perfil replica. Espera hasta ver streaming. En PowerShell:

~~~powershell
docker compose exec db psql -U postgres -c "SELECT state,sync_state,replay_lsn FROM pg_stat_replication"
python tests/integration.py
Start-Sleep 3
Get-Content infra/check.sql | docker compose exec -T db psql -U postgres
Get-Content infra/check.sql | docker compose --profile replica exec -T standby psql -U postgres
~~~

Compara conteos y hashes sin escrituras concurrentes. La primera bandera debe ser falsa en db y verdadera en standby. Si hay retraso espera a que replay_lsn avance. El servidor secundario no se promueve automáticamente. Un retraso que exceda la retención WAL puede exigir una nueva copia base. No borres el primario. El perfil replica requiere conservar el mismo .env y detenerlo con docker compose --profile replica down.

## Laboratorio Linux nativo verificado

Usa un entorno aislado sin otros usuarios, cuenta sin privilegios y puertos 55432, 55433, 8101–8104, 8080 y 8443 disponibles. El banco crea clústeres temporales con confianza local, nunca conectarlos a datos reales. Requiere PostgreSQL 16 con sus binarios en PATH, Caddy 2.11, Python 3.12, curl, Bash, OpenSSL y Git. En el ejecutor se usaron los binarios de pgserver 0.1.4, Chromium alternativo con variable CHROMIUM y Caddy 2.11.9.

~~~bash
python -m pip install -r requirements.txt playwright
python -m playwright install chromium
SHOT=movil.png bash tests/native.sh
bash tests/native.sh direct
~~~

El primer comando de prueba automatiza TLS, contratos, integración, interfaz, pérdida de una instancia, apagado del consumidor, reinicio de PostgreSQL y réplica física. Los primeros intentos de curl pueden fallar mientras arranca Uvicorn. El modo direct reproduce la topología de la prueba larga original sin proxy. Los archivos temporales contienen datos ficticios y se conservan localmente para diagnóstico. La evidencia está en [laboratorio.txt](evidencias/laboratorio.txt) y [movil.png](evidencias/movil.png).

## Observabilidad

En Compose consulta Prometheus sin abrir un puerto al exterior con docker compose exec prometheus wget -qO- http://localhost:9090/api/v1/targets. En Kind usa el port-forward documentado y entra en http://localhost:9090. Consulta up para detectar destinos caídos y despliega las siguientes consultas en Graph.

~~~promql
sum by(service) (rate(http_seconds_count[2m]))
sum by(service,code) (rate(http_seconds_count{code=~"4..|5.."}[2m]))
histogram_quantile(0.95, sum by(le,service) (rate(http_seconds_bucket[2m])))
~~~

Las métricas internas incluyen sondas. Filtra route="/cases/{folio}" para ver operaciones del detalle, incluidas escrituras. El SLI de cliente se obtiene del JSON. Si crece la cola sin entregar, revisa los logs de notifications y la conectividad con PostgreSQL. Sin Grafana en este laboratorio.

## Corrida larga del 14 de diciembre de 2026

En SD/proytecto se ejecutó REV=$(git rev-parse HEAD) python tests/load.py con AUTH_URL, TICKETS_URL y NOTIFICATIONS_URL apuntando a 127.0.0.1 en puertos 8101, 8102 y 8103 respectivamente. Linux, Python 3.12, FastAPI, Uvicorn con un proceso por servicio, PostgreSQL 16.2. El generador compartió máquina con los servicios. No hubo aislamiento dedicado de CPU. Registro de inicio UTC previo al calentamiento en el resumen. El identificador 3d7a807 corresponde al historial local de desarrollo, previo a la publicación agrupada en GitHub. La prueba larga precede a los ajustes de replicación y de etiqueta X-Instance. No se extrapola a AWS ni a Kind.

| SLI | Umbral | Obtenido |
|---|---|---|
| p95 de aciertos | ≤500 ms | 25.93 ms |
| 200 y folio esperado | ≥99 % | 11 814 de 11 814 |
| Avisos en cinco segundos | ≥99 % | 100 de 100, máximo 562.46 ms redondeado hacia arriba |

Los 197 sondeos de bandeja no cuentan como lecturas de ticket. No hubo fallos observados en las consultas, ni cierres rechazados en esta corrida. Los tres objetivos se alcanzaron en la configuración medida. No se caracterizó el punto de saturación. Recalcula desde la raíz:

~~~powershell
python tests/audit.py docs/evidencias/carga.json.gz
~~~

[Resumen](evidencias/resumen.txt) · [Datos sin credenciales](evidencias/carga.json.gz)
