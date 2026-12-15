# Mesa de ayuda de laboratorios · ESCOM-IPN

Implementación independiente para Sistemas Distribuidos, 7CV1. Interfaz en español, FastAPI, PostgreSQL 16, Caddy y Prometheus. Solo datos ficticios. Consulta [pruebas y límites](docs/PRUEBAS.md), [arquitectura](docs/ARQUITECTURA.md), [Kind](docs/KIND.md) e [integración segura](docs/GUIA_INTEGRACION_SD.md).

## Windows 11 · PowerShell

Instala Git, Python 3.12 y Docker Desktop con contenedores Linux y Compose v2. Inicia Docker Desktop. Usa una sesión de Git con acceso al repositorio privado. Si ya extrajiste el ZIP o estás dentro de SD/proytecto, omite las primeras dos líneas y abre PowerShell en la carpeta que contiene compose.yaml.

~~~powershell
git clone https://github.com/zxeus-gif/mesa-ayuda-sistemas-distribuidos.git
Set-Location mesa-ayuda-sistemas-distribuidos
py -3.12 setup.py
docker compose config --quiet
docker compose up -d --build
docker compose ps -a
Get-Content .env | Select-String '^DEMO_PASSWORD='
Start-Process http://localhost:8080
~~~

En Linux cambia py -3.12 por python3 y consulta la clave con grep '^DEMO_PASSWORD=' .env. Genera .env una sola vez y consérvalo junto al volumen. El script rechaza sobrescribirlo. Los datos iniciales se insertan solo si faltan. No publiques la clave. Si se ocupa 8080, libera el puerto o cambia solo el lado del host en compose.yaml y ajusta BASE para las pruebas. El contenedor migrate debe concluir con código 0. Si algo falla, revisa docker compose logs db migrate web tickets. Para suspender usa docker compose down sin -v.

## Demostración en cuatro pestañas

Cada pestaña mantiene su token en memoria hasta recargar o cerrar sesión. Las cuentas de prueba comparten únicamente la contraseña local DEMO_PASSWORD. Puedes registrar otro solicitante con clave propia.

1. Entra como **ana**, pulsa Nuevo ticket y captura «PC sin internet», «Laboratorio 4», «El equipo 7 perdió conexión». Copia el folio ES-… del detalle.
2. Como **coord**, busca el folio, ábrelo y asigna a **soporte**. El panel permite reasignar a **redes**, suspender su acceso y consultar pendientes. Reasigna los pendientes de un agente suspendido.
3. Como **soporte**, pulsa Tickets para refrescar, abre el folio y toma el caso. Guarda un avance y luego escribe la solución y pulsa Resolver.
4. Con **ana**, abre Avisos, actualiza y entra al folio. Comprueba solución e historial. Como **luis**, busca ese folio. La API debe devolver 404 si se intenta leer directamente.

## API y operación

Swagger por servicio en [usuarios](http://localhost:8080/api/auth/docs), [tickets](http://localhost:8080/api/tickets/docs) y [avisos](http://localhost:8080/api/notifications/docs). Cada servicio expone /openapi.json, /live y /health bajo su prefijo. En Swagger usa POST /login y pega solo el token en Authorize. La interfaz ordinaria no necesita Swagger.

| Prefijo | Método y recurso | Permiso |
|---|---|---|
| /api/auth | POST /register, POST /login | Público. El registro crea solo solicitantes |
| /api/auth | DELETE /session | Sesión actual |
| /api/auth | GET /agents y PATCH /agents/{name}?active=false | Coordinación |
| /api/tickets | POST /cases | Solicitante |
| /api/tickets | GET /cases y GET /cases/{folio} | Propietario, responsable o coordinación. El detalle contiene history |
| /api/tickets | PATCH /cases/{folio} | Coordinador asigna. Agente responsable toma, registra avance o resuelve |
| /api/notifications | GET /inbox | Destinatario autenticado |

Ejemplos de cuerpos para PATCH en orden de ejecución.

~~~json
{"action":"asignar","agent":"soporte"}
~~~
~~~json
{"action":"tomar"}
~~~
~~~json
{"action":"resolver","note":"Se sustituyó el cable de red."}
~~~

201 indica alta, 200 operación correcta, 401 sesión inválida, 403 rol incorrecto, 404 recurso no visible, 409 transición en conflicto, 422 datos inválidos y 503 indisponibilidad del servicio. Caddy puede responder 502 si falla el destino.

## HTTPS local

HTTP queda en loopback para la demo. Para verificar HTTPS con la autoridad local de Caddy usa los comandos siguientes. No instales la autoridad globalmente. El certificado raíz público es distinto de su clave privada.

~~~powershell
docker compose cp web:/data/caddy/pki/authorities/local/root.crt ./mesa.crt
curl.exe --cacert mesa.crt https://localhost:8443/api/tickets/health
~~~

Para datos reales se necesita endurecimiento adicional. Consulta [decisiones y exposición](docs/ARQUITECTURA.md). La edición final distingue los resultados informados en Windows del ensayo Linux reproducible.

## Evidencias y evaluación

[Reporte de 10 páginas](docs/Reporte.pdf) · [Rúbrica y pendientes](docs/RUBRICA.md) · [Bitácora](bitacora/implementacion.md) · [Captura móvil](docs/evidencias/movil.png)

La prueba directa local registró 11 814 consultas correctas, p95 de 25.93 ms y 100 avisos a tiempo de 100 resoluciones. Para auditar ejecuta python tests/audit.py docs/evidencias/carga.json.gz. Los resultados de Linux nativo no certifican el despliegue de contenedores.


## Validación F3, F4, F5 y F7 sin interrumpir la demo pública

Para instalaciones Windows en las que Docker Compose y Cloudflare usan el puerto local **18080**, ejecutar el laboratorio Kind en **18081** y consultar [la guía paso a paso de Windows y evidencias](docs/EJECUCION_F3_F5_F7_WINDOWS.md). Incluye un [script para verificar Pods, seguridad, HPA, particiones y autocuración](scripts/validar-laboratorio.ps1). Los comandos no eliminan los volúmenes de Docker Compose. Crear Kind comparte recursos de Docker Desktop, por lo que hay que comprobar memoria y CPU disponibles.

**Actualización documental del 15 de diciembre de 2026.** El operador comunicó el despliegue en p5. Las pruebas de Linux y los datos informados en Windows se distinguen en el índice. Los documentos previos conservan el estado de su fecha.

## Entrega final

[Reporte PDF](docs/Reporte_Final.pdf) · [Editable](docs/Reporte_Final.md) · [Fuentes y evidencias](docs/EVIDENCIAS_REPORTE.md) · [Bitácoras](bitacora/)

### Verificación de la instalación existente en p5

Para una instalación activa, omite los pasos de creación, reinicio y migración. En PowerShell consulta primero el contexto y los recursos. Los puertos 18080 y 18081 pertenecen al laboratorio descrito. El archivo Compose del repositorio declara 8080 como valor local predeterminado.

~~~powershell
kind get clusters
kubectl --context kind-p5 -n mesa get deploy,pods,svc,pvc,jobs
curl.exe -fsS http://localhost:18080/api/auth/health
~~~

Solo si no está abierto el reenvío y el puerto está libre, ejecuta en otra terminal:

~~~powershell
kubectl --context kind-p5 -n mesa port-forward svc/web 18081:8080
~~~

~~~powershell
foreach ($s in 'auth','tickets','notifications') {
  curl.exe -fsS "http://localhost:18081/api/$s/health"
}
~~~

Para reproducir desde cero en un clúster p5 de ensayo existente sin la aplicación, sigue [el procedimiento por etapas](docs/EJECUCION_F3_F5_F7_WINDOWS.md). Primero usa Preflight, después PrepararDB con -KindCluster p5 y, una vez listos db y migrate, PrepararApps con -KindCluster p5. Evita repetir la preparación de base o superponer el despliegue completo. La entrada de Cloudflare se mantiene independiente.
