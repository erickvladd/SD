# Laboratorio F3/F4/F5/F7 - Windows PowerShell 5.1+
# Aislamiento: opera solamente el contexto kind-mesa y NO detiene Docker Compose.
param(
    [ValidateSet('Preflight','PrepararDB','PrepararApps','Desplegar','Estado','Datos','Seguridad','Red','HPA','Resiliencia','Persistencia')]
    [string]$Accion = 'Preflight',
    [switch]$ConfirmarPrueba,
    [switch]$PermitirMemoriaLimitada,
    [ValidateSet('mesa','p5')]
    [string]$KindCluster = 'mesa'
)
$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$evidencia = Join-Path (Get-Location).Path 'docs\evidencias\lab-windows'
New-Item -ItemType Directory -Force -Path $evidencia | Out-Null
$sello = Get-Date -Format 'yyyyMMdd_HHmmss'

function Exigir([string]$programa) {
    if (-not (Get-Command $programa -ErrorAction SilentlyContinue)) {
        throw "Falta $programa. Consulta docs/EJECUCION_F3_F5_F7_WINDOWS.md."
    }
}
function K {
    & kubectl --context "kind-$KindCluster" -n mesa @args
}
function Guardar([string]$nombre, [scriptblock]$accion) {
    $ruta = Join-Path $evidencia ($sello + '_' + $nombre + '.txt')
    & $accion 2>&1 | Tee-Object -FilePath $ruta
    if ($LASTEXITCODE -ne 0) { throw "Comando fallido: $nombre. Revisa $ruta" }
    Write-Host "Evidencia: $ruta" -ForegroundColor Green
}
function PrepararCliente {
    if (-not (Test-Path '.env')) { throw 'No existe .env local. No se crearan claves nuevas.' }
    $linea = (Get-Content '.env' | Select-String '^DEMO_PASSWORD=' | Select-Object -First 1).Line
    if (-not $linea) { throw 'No existe DEMO_PASSWORD en .env.' }
    $env:DEMO_PASSWORD = ($linea -split '=', 2)[1]
    $env:BASE = 'http://127.0.0.1:18081/api'
    $env:REV = (git rev-parse HEAD)
}

if ($Accion -eq 'Preflight') {
    foreach ($p in @('docker','git','py','kind','kubectl')) {
        $x = Get-Command $p -ErrorAction SilentlyContinue
        if ($x) { Write-Host ("DISPONIBLE: " + $p) } else { Write-Warning ("FALTA: " + $p) }
    }
    Exigir docker
    Guardar 'docker' { docker compose ps -a }
    Guardar 'docker-recursos' { docker info --format 'CPU={{.NCPU}} MEMORIA_BYTES={{.MemTotal}}' }
    Guardar 'api-compose' { curl.exe --silent --show-error -i http://127.0.0.1:18080/api/auth/health }
    if (Get-Command kind -ErrorAction SilentlyContinue) { kind get clusters }
    if (Get-Command kubectl -ErrorAction SilentlyContinue) { kubectl version --client }
    Write-Host 'Preflight terminado. No se modifico el despliegue Compose ni Cloudflare.'
    exit
}
Exigir kubectl
Exigir kind


if ($Accion -eq 'PrepararDB') {
    # Etapa de menor consumo: PostgreSQL + PVC + migracion en p5/mesa.
    # No modifica la instalacion Compose ni el namespace default.
    if ($KindCluster -ne 'p5') {
        throw 'PrepararDB solo esta habilitado sobre el cluster existente p5.'
    }
    Exigir py
    if (-not (Test-Path '.env')) { throw 'No existe .env local. No se generaran secretos nuevos.' }
    $existentes = @(& kind get clusters)
    if ($existentes -notcontains 'p5') { throw 'El cluster p5 no existe.' }
    $imagenListado = (& docker exec p5-control-plane crictl images 2>&1 | Out-String)
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo consultar imagenes en p5.' }
    if ($imagenListado -notmatch 'mesa-api') { throw 'La imagen mesa-api no esta cargada en p5.' }
    if ($imagenListado -notmatch 'mesa-web') { throw 'La imagen mesa-web no esta cargada en p5.' }
    $deployDb = & kubectl --context kind-p5 -n mesa get deployment db --ignore-not-found -o name
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo consultar el namespace mesa.' }
    if ($deployDb) {
        throw 'Ya existe deployment/db en mesa. Inspeccionar antes de ejecutar nuevamente.'
    }
    $bytes = [double](& docker info --format '{{.MemTotal}}')
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo consultar memoria de Docker.' }
    Write-Host ("Memoria total Docker: {0:N2} GiB" -f ($bytes / 1GB))
    if ($bytes -lt 5GB) {
        throw 'Docker dispone de menos de 5 GiB. No se desplegara PostgreSQL.'
    }
    Write-Host 'Preparando solo BD en p5/mesa, sin iniciar auth/tickets/web/Prometheus.'
    $env:MESA_KIND_CLUSTER = 'p5'
    $env:MESA_USE_PRELOADED_IMAGES = '1'
    $env:MESA_KIND_STAGE = 'db'
    try {
        py infra/kind.py
        if ($LASTEXITCODE -ne 0) { throw 'Fallo la preparacion de PostgreSQL en Kind. Revisar Pods y Job.' }
        Guardar 'kind-db-etapa' { K get 'pods,jobs,svc,pvc' -o wide }
    } finally {
        Remove-Item Env:MESA_KIND_STAGE -ErrorAction SilentlyContinue
        Remove-Item Env:MESA_USE_PRELOADED_IMAGES -ErrorAction SilentlyContinue
        Remove-Item Env:MESA_KIND_CLUSTER -ErrorAction SilentlyContinue
    }
    exit
}


if ($Accion -eq 'PrepararApps') {
    # Solo desplegar las APIs, Caddy y Prometheus en el namespace mesa de Kind p5.
    # Preserva los Secrets, PVC, DB y Job ya comprobados. Nunca toca Compose.
    if ($KindCluster -ne 'p5') { throw 'PrepararApps solo funciona sobre el cluster p5.' }
    Exigir py
    $actual = @(& kind get clusters)
    if ($actual -notcontains 'p5') { throw 'Falta el cluster p5.' }
    $bytes = [double](& docker info --format '{{.MemTotal}}')
    if ($LASTEXITCODE -ne 0) { throw 'No fue posible consultar memoria de Docker.' }
    Write-Host ("RAM asignada a Docker: {0:N2} GiB" -f ($bytes / 1GB))
    if ($bytes -lt 5GB) { throw 'Menos de 5 GiB asignados. No se iniciaran las APIs.' }

    $db = & kubectl --context kind-p5 -n mesa get deployment db -o json | ConvertFrom-Json
    if ($LASTEXITCODE -ne 0 -or $db.status.readyReplicas -lt 1) {
        throw 'PostgreSQL no esta listo. No se iniciaran las APIs.'
    }
    $job = & kubectl --context kind-p5 -n mesa get job migrate -o json | ConvertFrom-Json
    if ($LASTEXITCODE -ne 0 -or $job.status.succeeded -lt 1) {
        throw 'Migracion no terminada. No se iniciaran las APIs.'
    }
    $imagenListado = (& docker exec p5-control-plane crictl images 2>&1 | Out-String)
    if ($LASTEXITCODE -ne 0 -or $imagenListado -notmatch 'mesa-api' -or $imagenListado -notmatch 'mesa-web') {
        throw 'Las imagenes mesa-api y mesa-web no estan cargadas.'
    }
    $health = & curl.exe --silent --show-error --fail http://127.0.0.1:18080/api/auth/health
    if ($LASTEXITCODE -ne 0) { throw 'La instalacion original no responde; detener el despliegue.' }
    Write-Host "Compose sigue respondiendo: $health"
    $existe = & kubectl --context kind-p5 -n mesa get deployment auth --ignore-not-found -o name
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo revisar el namespace mesa.' }
    if ($existe) { throw 'La API auth ya esta desplegada. Revisar estado antes de repetir.' }
    $env:MESA_KIND_CLUSTER = 'p5'
    $env:MESA_KIND_STAGE = 'apps'
    $env:MESA_USE_PRELOADED_IMAGES = '1'
    try {
        py infra/kind.py
        if ($LASTEXITCODE -ne 0) { throw 'La etapa Apps fallo; revisar kubectl get pods y eventos. No repetir PrepararDB.' }
        Guardar 'kind-apps-etapa' { K get 'pods,deploy,svc,pvc' -o wide }
    } finally {
        Remove-Item Env:MESA_KIND_CLUSTER -ErrorAction SilentlyContinue
        Remove-Item Env:MESA_KIND_STAGE -ErrorAction SilentlyContinue
        Remove-Item Env:MESA_USE_PRELOADED_IMAGES -ErrorAction SilentlyContinue
    }
    exit
}

if ($Accion -eq 'Desplegar') {
    # El laboratorio compartira CPU/RAM con Compose y Cloudflare.
    # Conservar el servicio actual es mas importante que iniciar Kind con recursos insuficientes.
    $memoriaBytes = [double](docker info --format '{{.MemTotal}}')
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo consultar la memoria de Docker Desktop.' }
    if ($memoriaBytes -lt 7GB -and -not $PermitirMemoriaLimitada) {
        $gb = [math]::Round($memoriaBytes / 1GB, 2)
        throw "Docker dispone de $gb GiB; se recomienda al menos 7 GiB asignados para Compose + Kind. No se ha modificado el sistema actual. Revisa la RAM fisica o usa -PermitirMemoriaLimitada solo si aceptas el riesgo de saturacion."
    }
    Exigir py
    if (-not (Test-Path '.env')) { throw 'Falta .env. No se regeneraran las contrasenas.' }
    # infra/kind.py crea su propia base/PVC: no usa los volumenes de Compose.
    # Usa el Python predeterminado del launcher; 3.12 no es imprescindible.
    $pyVersion = (& py --version 2>&1)
    if ($LASTEXITCODE -ne 0) { throw 'El launcher py no encuentra ningun Python instalado.' }
    Write-Host "Python: $pyVersion"
    if ($KindCluster -eq 'p5') {
        $clusters = @(& kind get clusters)
        if ($clusters -notcontains 'p5') { throw 'No existe p5. No crearemos otro cluster automaticamente.' }
        $imagenes = (& docker exec p5-control-plane crictl images 2>&1 | Out-String)
        if ($LASTEXITCODE -ne 0) { throw 'No se pudieron comprobar las imagenes cargadas en p5.' }
        foreach ($nombre in @('mesa-api','mesa-web')) {
            if ($imagenes -notmatch [regex]::Escape($nombre)) {
                throw "Falta imagen $nombre en p5. Detenido antes del despliegue."
            }
        }
        # Los servicios ya estan cargados: evita compilar y consumir memoria adicional.
        $env:MESA_USE_PRELOADED_IMAGES = '1'
    } else {
        Remove-Item Env:MESA_USE_PRELOADED_IMAGES -ErrorAction SilentlyContinue
    }
    $env:MESA_KIND_CLUSTER = $KindCluster
    py infra/kind.py
    if ($LASTEXITCODE -ne 0) { throw 'Fallo infra/kind.py; revisar Pods y eventos antes de continuar.' }
    # Solo laboratorio Kind: Metrics Server usa certificados kubelet autofirmados.
    kubectl --context "kind-$KindCluster" apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
    if ($LASTEXITCODE -ne 0) { throw 'Fallo instalacion de Metrics Server.' }
    $ms = kubectl --context "kind-$KindCluster" -n kube-system get deployment metrics-server -o json | ConvertFrom-Json
    if (@($ms.spec.template.spec.containers[0].args) -notcontains '--kubelet-insecure-tls') {
        kubectl --context "kind-$KindCluster" -n kube-system patch deployment metrics-server --type=json -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
        if ($LASTEXITCODE -ne 0) { throw 'No se pudo ajustar TLS del Metrics Server local.' }
    }
    kubectl --context "kind-$KindCluster" -n kube-system rollout status deployment/metrics-server --timeout=240s
    if ($LASTEXITCODE -ne 0) { Write-Warning 'Metrics Server aun no esta listo. Revisar sus logs.' }
    Guardar 'despliegue' { K get 'pods,deploy,svc,pvc,hpa' -o wide }
    exit
}

if ($Accion -eq 'Estado') {
    Guardar 'recursos' { K get 'pods,deploy,svc,pvc,hpa' -o wide }
    Guardar 'hpa' { K describe hpa tickets }
    Guardar 'policies' { K get networkpolicy }
    exit
}

if ($Accion -eq 'Datos') {
    Guardar 'particiones' {
        K exec deployment/db -- psql -U postgres -d postgres -c "SELECT inhrelid::regclass AS particion FROM pg_inherits WHERE inhparent = 'history'::regclass ORDER BY 1;"
    }
    Guardar 'datos-por-particion' {
        K exec deployment/db -- psql -U postgres -d postgres -c 'SELECT tableoid::regclass AS particion, count(*) FROM history GROUP BY 1 ORDER BY 1;'
    }
    Guardar 'pvc' { K get pvc pgdata -o wide }
    exit
}

if ($Accion -eq 'Seguridad') {
    Guardar 'policies' { K get networkpolicy -o wide }
    Guardar 'serviceaccounts' { K get pods -o 'custom-columns=NOMBRE:.metadata.name,SA_TOKEN:.spec.automountServiceAccountToken' }
    Guardar 'secretos-solo-nombres' { K get secrets -o 'custom-columns=NOMBRE:.metadata.name,TIPO:.type' }
    Guardar 'postgres-no-publico' { K get svc db -o wide }
    Guardar 'permisos-db' {
        K exec deployment/db -- psql -U postgres -d postgres -c "SELECT rolname,rolsuper,rolcreatedb,rolcreaterole,rolreplication FROM pg_roles WHERE rolname IN ('auth','tickets','notifications') ORDER BY rolname;"
    }
    Write-Host 'No se exportaron valores de Secrets ni contrasenas.'
    exit
}

if ($Accion -eq 'Red') {
    $pod = 'netprobe-f5'
    try {
        K run $pod --image=busybox:1.36 --restart=Never --labels=app=netprobe --command -- sleep 300
        if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear el Pod de prueba.' }
        K wait --for=condition=Ready ('pod/' + $pod) --timeout=120s
        if ($LASTEXITCODE -ne 0) { throw 'El Pod de prueba no estuvo listo. Revisa eventos o acceso a imagen.' }
        Write-Host 'Intento de conectar desde Pod no autorizado a PostgreSQL:'
        K exec $pod -- nc -z -w 3 db 5432
        $resultado = $LASTEXITCODE
        $ruta = Join-Path $evidencia ($sello + '_segmentacion.txt')
        if ($resultado -eq 0) {
            'NO ACREDITADO: Pod no autorizado alcanzo db:5432; verificar CNI y NetworkPolicy.' | Tee-Object -FilePath $ruta
        } else {
            'BLOQUEO OBSERVADO: Pod no autorizado no pudo conectar a db:5432. Comprobar tambien un flujo permitido.' | Tee-Object -FilePath $ruta
        }
        Write-Host "Evidencia: $ruta"
    } finally {
        K delete pod $pod --ignore-not-found --wait=false
    }
    exit
}

if ($Accion -eq 'HPA') {
    $ruta = Join-Path $evidencia ($sello + '_hpa_serie.txt')
    for ($i = 0; $i -lt 24; $i++) {
        ('MUESTRA ' + $i + ' / ' + (Get-Date -Format o)) | Tee-Object -FilePath $ruta -Append
        K get hpa tickets | Tee-Object -FilePath $ruta -Append
        K get deploy tickets | Tee-Object -FilePath $ruta -Append
        K top pods -l app=tickets 2>&1 | Tee-Object -FilePath $ruta -Append
        Start-Sleep -Seconds 15
    }
    Write-Host "Serie de HPA guardada en $ruta"
    exit
}

if ($Accion -eq 'Resiliencia') {
    if (-not $ConfirmarPrueba) { throw 'Agrega -ConfirmarPrueba para autorizar borrar UN Pod de tickets SOLO en Kind.' }
    Guardar 'pods-antes-fallo' { K get pods -l app=tickets -o wide }
    $actual = K get pods -l app=tickets -o json | ConvertFrom-Json
    if (@($actual.items).Count -lt 2) { throw 'Se requieren al menos dos Pods de tickets antes del ensayo.' }
    $nombre = $actual.items[0].metadata.name
    Write-Host "Eliminando solo el Pod Kind: $nombre"
    K delete pod $nombre --wait=false
    if ($LASTEXITCODE -ne 0) { throw 'Fallo la eliminacion del Pod.' }
    K rollout status deployment/tickets --timeout=240s
    if ($LASTEXITCODE -ne 0) { throw 'El Deployment no se recupero en 240 segundos.' }
    Guardar 'pods-despues-fallo' { K get pods -l app=tickets -o wide }
    exit
}

if ($Accion -eq 'Persistencia') {
    if (-not $ConfirmarPrueba) { throw 'Agrega -ConfirmarPrueba para autorizar reinicio de PostgreSQL SOLO en Kind.' }
    PrepararCliente
    Write-Host 'Se requiere port-forward de Kind en 18081 y dependencias Python.'
    $salida = @(python tests/integration.py)
    if ($LASTEXITCODE -ne 0) { throw 'La integracion previa fallo; NO se reiniciara PostgreSQL.' }
    $folio = [string]$salida[-1]
    $salida | Out-File (Join-Path $evidencia ($sello + '_integracion-antes.txt')) -Encoding utf8
    K rollout restart deployment/db
    if ($LASTEXITCODE -ne 0) { throw 'Fallo reiniciar DB de Kind.' }
    K rollout status deployment/db --timeout=240s
    if ($LASTEXITCODE -ne 0) { throw 'PostgreSQL Kind no recupero disponibilidad.' }
    Guardar 'persistencia-despues' { python tests/integration.py $folio }
    Write-Host "Folio de laboratorio verificado: $folio"
}
