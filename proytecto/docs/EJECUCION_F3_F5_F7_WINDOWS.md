# Ejecución F3/F4/F5/F7 en Windows 11 sin apagar Cloudflare

**Estado:** procedimiento preparado; no representa una ejecución observada en la computadora del usuario.
**Ámbito:** laboratorio Kind separado de la Mesa de Ayuda Docker Compose expuesta por Cloudflare.
**Prohibido:** `docker compose down -v`, `docker volume prune`, `kind delete cluster`, borrar `.env` o compartir credenciales.
**Advertencia:** Kind consume CPU/RAM de Docker Desktop; si faltan recursos puede degradar el sistema actual. No iniciar el despliegue si Docker no dispone de recursos suficientes.

## Reutilizar Kind `p5` ya existente

En Windows se observó un nodo de `p5` Ready, el Deployment `mi-app` con 2/2 réplicas y un consumo de recursos solicitado por los Pods de aproximadamente 950m de CPU y 290Mi de RAM. **No se ha instalado Mesa en ese clúster todavía.** El clúster de la práctica no debe borrarse ni reemplazarse.

Esta rama admite elegir el clúster `p5`, manteniendo todo el proyecto en su propio namespace `mesa`. El script Python usa la versión disponible a través de `py`, sin exigir Python 3.12 en Windows; las imágenes Docker siguen utilizando Python 3.12.

~~~powershell
cd $HOME\Documents\mesa-ayuda-sistemas-distribuidos
git pull --ff-only
py --version
kubectl --context kind-p5 get deployments -A
kubectl --context kind-p5 get ns mesa --ignore-not-found
~~~

**Precaución de recursos:** Docker Desktop tiene 5.26 GiB asignados. El verificador bloquea por defecto los despliegues que dispongan de menos de 7 GiB. La opción `-PermitirMemoriaLimitada` permite usar el clúster `p5` si el usuario ha comprobado el consumo y acepta el riesgo de que Windows se quede sin memoria. Detener la operación si la aplicación publicada se vuelve lenta; no detener Compose ni Cloudflare como parte de estas pruebas.

### Primera etapa con RAM limitada: solo PostgreSQL y migración

Con las imágenes `mesa-api:local` y `mesa-web:local` ya cargadas en `p5` y el namespace `mesa` creado, se preparó una opción menos exigente que desplegar todo a la vez:

~~~powershell
git pull --ff-only
.\scripts\validar-laboratorio.ps1 -Accion PrepararDB -KindCluster p5
kubectl --context kind-p5 -n mesa get pods,job,svc,pvc
curl.exe --silent --show-error -i http://127.0.0.1:18080/api/auth/health
~~~

Esta etapa aplica las NetworkPolicies, crea los Kubernetes Secrets desde el archivo `.env` **sin mostrar sus valores**, inicializa PostgreSQL con un PVC separado y ejecuta el Job de migración. No inicia auth, tickets, notifications, web ni Prometheus en Kubernetes. Tampoco modifica la base de datos de Compose ni toca `default/mi-app`. Se detiene si Docker reporta menos de 5 GiB asignados o si `deployment/db` ya existe en `mesa`, para evitar reiniciarlo accidentalmente.

Resultado esperado que debe verificarse: `deployment/db` listo, `pod/db-...` en estado Running, `job/migrate` Complete y `pvc/pgdata` Bound; Compose debe seguir respondiendo 200 en 18080. La etapa puede consumir memoria adicional del mismo Docker Desktop: detener nuevos despliegues y diagnosticar si el equipo se degrada. Captura `F7_08_postgresql_kind.png`.

### Segunda etapa: APIs, Caddy y Prometheus (base ya preparada)

**No repetir `PrepararDB` ni el comando completo `Desplegar` después de haber confirmado que `deployment/db` y `job/migrate` funcionan.** Esta etapa verifica ambos recursos sin modificarlos y despliega las APIs más Caddy/Prometheus.

~~~powershell
cd $HOME\Documents\mesa-ayuda-sistemas-distribuidos
git pull --ff-only
.\scripts\validar-laboratorio.ps1 -Accion PrepararApps -KindCluster p5
kubectl --context kind-p5 -n mesa get 'pods,deploy,svc,pvc' -o wide
curl.exe --silent --show-error http://127.0.0.1:18080/api/auth/health
~~~

Se esperan deployments `auth` 1/1, `tickets` 2/2, `notifications` 1/1, `web` 1/1 y `prometheus` 1/1. Los Pods `db` y `migrate` permanecen. No se aplica HPA ni Metrics Server en esta etapa. Si Prometheus necesita descargar su imagen puede tardar o mostrar ImagePullBackOff; comprobar eventos antes de reintentar. Mantener libre el puerto 18081 para el futuro `port-forward`. Este laboratorio comparte memoria con el servicio público, por lo que se debe parar ante inestabilidad; no modificar ni reiniciar Docker Desktop para aumentar memoria mientras Cloudflare está activo.

**Evidencia:** `F7_09_microservicios_kind.png`, con Pods, Deployments y la salud del sistema original. No considerar el despliegue verificado hasta tener READY y los servicios probados a través del port-forward.

Cuando el equipo esté libre para realizar el laboratorio:

~~~powershell
.\scripts\validar-laboratorio.ps1 -Accion Desplegar -KindCluster p5 -PermitirMemoriaLimitada
.\scripts\validar-laboratorio.ps1 -Accion Estado -KindCluster p5
kubectl --context kind-p5 -n mesa port-forward svc/web 18081:8080
~~~

Los comandos de otras secciones que especifiquen `kind-mesa` solo aplican al clúster nuevo `mesa`: para reutilizar `p5`, sustituir el contexto por `kind-p5` y añadir `-KindCluster p5` a todas las llamadas a `validar-laboratorio.ps1`. La carpeta de pruebas `mesa` tiene su propio PostgreSQL/PVC y no toca `default/mi-app`.

## 0. Traer esta rama sin perder el puerto 18080

Abrir una **nueva** PowerShell; conservar abiertas Docker Desktop y la consola del túnel:

~~~powershell
cd $HOME\Documents\mesa-ayuda-sistemas-distribuidos
git status --short
git fetch origin feature/verificacion-f3-f5-f7-kind
git switch --track origin/feature/verificacion-f3-f5-f7-kind
git status --short
~~~

Si la rama ya existe localmente, usar `git switch feature/verificacion-f3-f5-f7-kind`. Un cambio local `M compose.yaml` para el puerto 18080 es esperado; **no restaurarlo ni descartarlo**. Si Git impide cambiar de rama por conflictos, detenerse y revisar los cambios sin `reset --hard`.

## 1. Preflight (F6, seguridad del despliegue actual)

~~~powershell
.\scripts\validar-laboratorio.ps1 -Accion Preflight
~~~

Debe informar Docker activo, recursos disponibles, HTTP 200 en `http://127.0.0.1:18080/api/auth/health` y si `kind` / `kubectl` están instalados. No hay modificaciones de datos.

**Captura:** `docs/evidencias/lab-windows/F7_01_compose_preflight.png`.
**No continuar** si la API existente falla, si Docker Desktop carece de memoria libre o si los servicios están inestables.

## 2. Instalar herramientas (solo si faltan)

- Instalar `kind` para Windows y `kubectl` siguiendo las páginas oficiales: https://kind.sigs.k8s.io/docs/user/quick-start/ y https://kubernetes.io/docs/tasks/tools/install-kubectl-windows/
- Confirmar `kind version`, `kubectl version --client`, `py -3.12 --version`. Para el despliegue, basta con que `py --version` encuentre una versión Python compatible; el runtime de las imágenes Docker está fijado en Python 3.12. Para los tests, instala las dependencias en un entorno virtual de la versión disponible.
- En Docker Desktop dejar recursos suficientes para Compose + el clúster Kind. Es preferible al menos 4 CPU y unos 8 GB de RAM disponibles para Docker; si no, realizar las pruebas cuando el acceso público no esté en uso.

## 3. Desplegar F7 en un clúster independiente

~~~powershell
.\scripts\validar-laboratorio.ps1 -Accion Desplegar
.\scripts\validar-laboratorio.ps1 -Accion Estado
~~~

El script reutiliza `infra/kind.py` para crear `kind-mesa`, compilar imágenes, inicializar otro PostgreSQL sobre un PVC, migrar, desplegar 3 API, Caddy y Prometheus, y aplicar HPA. Después instala Metrics Server y, **solo en Kind**, agrega `--kubelet-insecure-tls` porque el kubelet suele tener certificados locales autofirmados. **No repetir esta excepción en producción.**

Resultados que se deben **comprobar**, no asumir:

- `kubectl --context kind-mesa -n mesa get deployments`: `auth`, `tickets`, `notifications`, `web`, `prometheus`, `db` con sus réplicas READY.
- `kubectl --context kind-mesa -n mesa get pods`: Pods `Running` / `Ready`.
- `kubectl --context kind-mesa -n mesa get svc`: Servicios internos `ClusterIP`.
- `kubectl --context kind-mesa -n mesa get pvc`: `pgdata` en `Bound`.
- `kubectl --context kind-mesa -n mesa get job migrate`: `Complete`.
- `kubectl --context kind-mesa -n mesa get hpa`: HPA `tickets` mín. 2, máx. 5. `<unknown>` indica que Metrics Server aún no entrega CPU.

**Capturas:** `F7_02_pods_deployments.png`, `F7_03_services_pvc.png`, `F7_04_metrics_server_hpa.png`.

## 4. Conectar únicamente el Kind (sin cambiar Cloudflare)

Abrir **otra terminal** y dejarla abierta:

~~~powershell
kubectl --context kind-mesa -n mesa port-forward svc/web 18081:8080
~~~

Abrir http://127.0.0.1:18081 y comprobar el login. La instalación Compose y Cloudflare siguen usando 18080.

Para pruebas Python en **otra terminal**, desde la raíz:

~~~powershell
if (-not (Test-Path .venv)) { py -3.12 -m venv .venv }
$env:Path = "$PWD\.venv\Scripts;" + $env:Path
python -m pip install -r requirements.txt
python -m pip install pyyaml kubernetes-validate
$env:DEMO_PASSWORD = ((Get-Content .env | Select-String '^DEMO_PASSWORD=').Line -split '=',2)[1]
$env:BASE = 'http://127.0.0.1:18081/api'
$env:REV = git rev-parse HEAD
python tests/integration.py
python tests/balance.py
~~~

La integración crea tickets **solo en la base Kind**, verifica roles, historial y avisos. `tests/balance.py` reutiliza conexiones: en un Service Kubernetes puede observar un único Pod aunque el balanceo por conexión funcione. No afirmar reparto entre Pods basándose solamente en esa prueba; guardar también endpoints y observar nuevas conexiones.

~~~powershell
kubectl --context kind-mesa -n mesa get endpointslices -l kubernetes.io/service-name=tickets -o wide
~~~

**Capturas:** `F7_05_interfaz_kind.png`, `F4_01_tickets_endpoints.png`.

## 5. F3: particiones, PostgreSQL y persistencia

~~~powershell
.\scripts\validar-laboratorio.ps1 -Accion Datos
~~~

Comprobar existencia de `h0` y `h1`, conteos de filas y PVC `Bound`. Si aún no hay eventos, primero ejecutar la integración del paso 4.

Con el port-forward 18081 activo y dependencias Python instaladas:

~~~powershell
.\scripts\validar-laboratorio.ps1 -Accion Persistencia -ConfirmarPrueba
~~~

Crea un folio en **Kind**, reinicia únicamente `deployment/db` de Kind y comprueba que el folio previo sigue resuelto. No reinicia ni altera el PostgreSQL de Docker Compose.

**Capturas:** `F3_01_particiones.png`, `F3_02_pvc_persistencia.png`.

Para replicación asíncrona existe evidencia previa del ensayo Linux en `docs/evidencias/laboratorio.txt` y el procedimiento adicional de `docs/PRUEBAS.md`. **No lanzar el script de réplica contra el PostgreSQL actual si hay usuarios activos**; el ensayo original no acredita una réplica corriendo hoy en Kind.

## 6. F5: permisos, secretos, aislamiento y cifrado

~~~powershell
.\scripts\validar-laboratorio.ps1 -Accion Seguridad
.\scripts\validar-laboratorio.ps1 -Accion Red
~~~

`Seguridad` enumera **solo nombres** de Secrets, políticas, tokens SA deshabilitados, ClusterIP de DB y flags de los roles SQL (`rolsuper=false`, etc.); no publica contraseñas.

`Red` crea un Pod de prueba sin el label de ningún servicio permitido, intenta conexión TCP a `db:5432` y elimina ese Pod al terminar:
- Si **no** puede conectar, registrar `BLOQUEO OBSERVADO` y comprobar además que Auth autorizado sí pueda acceder a PostgreSQL (por ejemplo al consultar `/api/auth/health`).
- Si **sí** conecta, registrar `NO ACREDITADO`. Una NetworkPolicy declarada no garantiza aislamiento: depende de la CNI instalada. Verificar soporte o usar otra CNI antes de afirmar éxito.

Para verificar aislamiento de redes Docker sin mostrar secretos:

~~~powershell
docker inspect -f '{{json .NetworkSettings.Networks}}' (docker compose ps -q web)
docker inspect -f '{{json .NetworkSettings.Networks}}' (docker compose ps -q auth)
docker inspect -f '{{json .NetworkSettings.Networks}}' (docker compose ps -q db)
~~~

Esperado: web en `edge/backend`, auth en `backend/storage`, db solo en `storage`. Los nombres reales llevan el prefijo del proyecto.

HTTPS del **Compose local** (solo certificado público de CA, nunca clave privada):

~~~powershell
docker compose cp web:/data/caddy/pki/authorities/local/root.crt .\mesa-local.crt
curl.exe --cacert .\mesa-local.crt https://localhost:8443/api/auth/health
~~~

La respuesta HTTP 200 demuestra TLS local de Caddy; el acceso por Cloudflare aporta HTTPS externo, **no cifrado automático entre todos los contenedores**. Los Secrets de Kubernetes son objetos de configuración, pero su codificación base64 no prueba cifrado en reposo. IAM de AWS/Azure no puede acreditarse si no existe un despliegue allí.

**Capturas:** `F5_01_roles_sql.png`, `F5_02_redes_docker.png`, `F5_03_networkpolicy_prueba.png`, `F5_04_https_local.png`, `F5_05_secretos_nombres.png`.

## 7. F7: Prometheus, observabilidad

Abrir otra PowerShell y mantener este reenvío:

~~~powershell
kubectl --context kind-mesa -n mesa port-forward svc/prometheus 19090:9090
~~~

Abrir http://127.0.0.1:19090/targets o consultar:

~~~powershell
(Invoke-RestMethod 'http://127.0.0.1:19090/api/v1/targets').data.activeTargets |
    Select-Object @{Name='INSTANCIA';Expression={$_.labels.instance}},health,lastError
~~~

Comprobar `health=up` para las instancias de auth, tickets y notifications. En la interfaz Prometheus, consultar:

~~~promql
up
sum by(service) (rate(http_seconds_count[2m]))
histogram_quantile(0.95, sum by(le,service) (rate(http_seconds_bucket[2m])))
~~~

**Capturas:** `F7_06_prometheus_targets.png`, `F7_07_prometheus_consultas.png`.

## 8. F4/F7: observar autoscaling REAL (subida y bajada)

Mantener port-forward de web (18081). Abrir **dos terminales**:

Terminal A (registra muestra cada 15 segundos durante 6 minutos):

~~~powershell
.\scripts\validar-laboratorio.ps1 -Accion HPA
~~~

Terminal B (desde el entorno Python configurado en paso 4):

~~~powershell
python tests/burst.py
~~~

Esperar el comportamiento del controlador:
- Inicial: 2 réplicas READY.
- Con carga suficiente y métricas CPU disponibles: HPA aumenta `desiredReplicas` (hasta 5).
- Después de cesar la carga: HPA reduce de nuevo hacia 2. El manifiesto de esta rama configura una estabilización de bajada de 60 s, pero el tiempo real depende de métricas y controlador.
- Si no escala, **NO declarar éxito**. Revisar `kubectl --context kind-mesa -n mesa describe hpa tickets`, `kubectl --context kind-mesa top pods -n mesa` y la CPU alcanzada. `kubectl scale` manual NO demuestra HPA.

**Capturas:** `F4_02_hpa_antes.png`, `F4_03_hpa_carga.png`, `F4_04_hpa_recuperacion.png`. Guardar el archivo `*_hpa_serie.txt`.

## 9. F7: eliminación de Pod y autocuración

Con las réplicas de tickets operativas:

~~~powershell
.\scripts\validar-laboratorio.ps1 -Accion Resiliencia -ConfirmarPrueba
~~~

Se elimina **un único Pod de tickets dentro de Kind**; el Deployment debe crear otro. Comparar nombres de Pods, READY y un GET de salud. No elimina contenedores Compose ni el túnel.

~~~powershell
curl.exe -i http://127.0.0.1:18081/api/tickets/health
~~~

**Capturas:** `F7_08_pod_antes.png`, `F7_09_pod_eliminado.png`, `F7_10_pod_recuperado.png`.

## 10. SLO, evidencia y cierre

Para una verificación rápida del cliente (NO sustituye los 100 avisos del protocolo F2):

~~~powershell
python tests/load.py --quick
~~~

Para el protocolo completo de 20 clientes, 600 s medidos y 100 avisos, ejecutar `python tests/load.py` contra Kind cuando el clúster esté estable; auditar el archivo JSON generado con `python tests/audit.py NOMBRE.json`. Registrar fecha, commit, sistema operativo, ruta a la API y límites. **La corrida nativa previa de 11,814 consultas no es una prueba Kind.**

Las salidas de `validar-laboratorio.ps1` se guardan en `docs/evidencias/lab-windows`. Tomar capturas auténticas usando Win+Shift+S; incluir en Git solamente evidencias revisadas y sin tokens, contraseñas, cookies o correos personales. No afirmar que se ejecutó un paso hasta tener su salida real.

**Para la entrega:** integrar esta aplicación en el repositorio `erickvladd/SD` dentro de `proytecto/` mediante PR después de pruebas y aprobación; actualizar README, reporte, bitácoras F3–F7, costos reales/verificados, contribución individual y declaración de IA. El PDF actual declara Kind no ejecutado: modificar esa afirmación únicamente cuando exista evidencia.
