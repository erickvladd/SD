# F7 · Kubernetes local

Requisitos: Docker Desktop Linux con 4 CPU y 8 GB disponibles, Python 3.12, kind y kubectl. **No detengas Docker Compose ni Cloudflare para este laboratorio**. La guía recomendada para Windows y los nombres de evidencias está en [EJECUCION_F3_F5_F7_WINDOWS.md](EJECUCION_F3_F5_F7_WINDOWS.md). Desde la raíz:

~~~powershell
if (!(Test-Path .env)) { py -3.12 setup.py }
py -3.12 infra/kind.py
kubectl --context kind-mesa -n mesa get pods,svc,pvc,hpa
kubectl --context kind-mesa -n mesa port-forward svc/web 18081:8080 18443:8443
~~~

El script crea el clúster mesa si falta, carga imágenes locales, genera Secrets por stdin, espera a PostgreSQL y ejecuta el Job de migración antes de iniciar las API. Al repetir, reemplaza el Job y reinicia los Deployments de aplicación. Los secretos de migración tienen mayor privilegio. No compartas acceso de lectura a Secrets. Su codificación no ofrece cifrado por sí sola. Los Pods no montan el token de ServiceAccount. Las políticas necesitan un CNI que las aplique. Comprueba el soporte del clúster antes de atribuir aislamiento a NetworkPolicy. ClusterIP limita la publicación externa.

En otra terminal abre http://localhost:18081. Para las pruebas establece `$env:BASE = 'http://127.0.0.1:18081/api'` y ejecuta la preparación Python de PRUEBAS.md. Usa el folio impreso en la última línea. Observa los Pods en una ventana adicional con kubectl --context kind-mesa -n mesa get pods -w.

~~~powershell
function Invoke-MesaKubectl { kubectl --context kind-mesa -n mesa @args }
$folio = (python tests/integration.py | Select-Object -Last 1)
Invoke-MesaKubectl logs -l app=tickets --tail=10
$pod = Invoke-MesaKubectl get pods -l app=tickets -o jsonpath='{.items[0].metadata.name}'
Invoke-MesaKubectl delete pod $pod --wait=false
python tests/balance.py 1
Invoke-MesaKubectl rollout status deployment/tickets
python tests/integration.py $folio
Invoke-MesaKubectl rollout restart deployment/db
Invoke-MesaKubectl rollout status deployment/db
python tests/integration.py $folio
Invoke-MesaKubectl port-forward svc/prometheus 19090:9090
~~~

Guarda nombre anterior y nuevo, solicitudes fallidas y tiempo de recuperación. PostgreSQL usa un PVC y estrategia Recreate con una instancia. Reiniciarlo implica pérdida temporal del servicio. Una réplica física se demuestra en el laboratorio separado de F3. El PVC no sobrevive necesariamente a eliminar el clúster.

## Elasticidad

El HPA usa 60 % de la solicitud de 100 milicores de CPU por Pod, mínimo 2, máximo 5 y estabilización de bajada de 60 segundos en este laboratorio. Requiere Metrics Server, independiente de Prometheus. Si kubectl top falla, instala la versión compatible para el clúster. Ejemplo para laboratorio Kind con certificados de kubelet autofirmados:

~~~powershell
kubectl --context kind-mesa apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
# En Windows, el script scripts/validar-laboratorio.ps1 -Accion Desplegar
# realiza el ajuste kubelet-insecure-tls solo si falta.
~~~

Solo en el clúster desechable, si los logs indican error de validación del certificado, añade a args del contenedor la opción --kubelet-insecure-tls. En producción usa certificados confiables. Espera las primeras muestras y revisa:

~~~powershell
kubectl --context kind-mesa top pods -n mesa
kubectl --context kind-mesa -n mesa get hpa -w
~~~

En otra ventana con BASE apuntando a 18081 ejecuta python tests/load.py. La carga F2 puede ser insuficiente para activar el umbral. Para una ráfaga independiente ejecuta python tests/burst.py y registra la CPU, réplicas y errores. Para probar escalado manual sin interferencia del controlador, elimina temporalmente solo el HPA y restáuralo después.

~~~powershell
Invoke-MesaKubectl delete hpa tickets
Invoke-MesaKubectl scale deployment/tickets --replicas=4
Invoke-MesaKubectl rollout status deployment/tickets
Invoke-MesaKubectl get pods -l app=tickets
Invoke-MesaKubectl apply -f infra/k8s/hpa.yaml
~~~

El Service distribuye conexiones entre endpoints listos. El reúso de conexiones puede sesgar una muestra corta. Nada de este apartado se ha medido en Kind todavía.
