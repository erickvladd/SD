# Índice de evidencias del reporte final

Revisión documental del 15 de diciembre de 2026. Base 5b0a720ef99bcfa5d3c1a7c37bf99a05d155622f. La fecha del registro Linux procede del inicio UTC de la prueba. La fecha de la sesión Windows no se infiere del nombre de una imagen.

| Fase | Soporte | Qué permite comprobar |
|---|---|---|
| F1 | [Arquitectura](ARQUITECTURA.md) y propuesta de equipo | Diseño y costo histórico. No equivale a factura. |
| F2 | [Muestras originales](evidencias/carga.json.gz) y [resumen](evidencias/resumen.txt) | 11 814 lecturas, 100 resoluciones y 197 sondeos. Gráfica por minuto en figura 2. |
| F3 | [Registro nativo](evidencias/laboratorio.txt) y [SQL](../infra/check.sql) | Particiones 7/15, réplica asíncrona, reinicio y hashes iguales. Las 2/0 filas son de otra sesión. |
| F4 | [Balanceo](../tests/balance.py) y registro nativo | Distribución 10/10 y 20/0 de la figura 3. [HPA](../infra/k8s/hpa.yaml) documenta configuración. |
| F5 | [Permisos](../services/init.py), [redes](../compose.yaml) y [políticas](../infra/k8s/network.yaml) | Diseño y resultados de permisos de API en Linux. El operador comunicó las pruebas SQL, aislamiento, HTTPS y exclusión de secretos en Windows. |
| F6 | [Captura de Chromium](evidencias/reporte-final/movil.png) y [prueba](../tests/web.py) | Figura 4. Folio ES-7EE092427D83, Linux, 390 × 1103 píxeles. Copia binaria del original movil.png, sin retoques. |
| F7 | [Guía](EJECUCION_F3_F5_F7_WINDOWS.md), [script](../scripts/validar-laboratorio.ps1) y [manifiestos](../infra/k8s/) | Procedimiento y configuración de p5. El operador comunicó seis Deployments, nueve Services, PVC, Job y salud. Las métricas de cuatro destinos corresponden a Compose. |

Las figuras 1 y 8 son diagramas técnicos. Las figuras 5 a 7 presentan detalles de las capturas 04, 05 y 10. El [reporte previo](Reporte.pdf) y la [bitácora original](../bitacora/implementacion.md) permanecen disponibles.

## Evidencias de acceso remoto · 14 de diciembre de 2026

Las once capturas originales corresponden a la interfaz web a través de Cloudflare Tunnel. La sesión de coordinación y la de erick_02 muestran casos distintos. Las imágenes documentan la operación de la aplicación, sin establecer por sí mismas la topología de red ni las métricas de Kind.

| Captura | Qué demuestra |
|---|---|
| [01-supervision-inicial.webp](evidencias/reporte-final/01-supervision-inicial.webp) | Supervisión inicial con dos tickets abiertos y sin asignar. |
| [02-caso-abierto.webp](evidencias/reporte-final/02-caso-abierto.webp) | PC sin internet, folio ES-298046A4D458 de ana, Laboratorio 4. |
| [03-asignacion-redes.webp](evidencias/reporte-final/03-asignacion-redes.webp) | Coordinación asignó el caso a redes a las 18:55:54. |
| [04-atencion-soporte.webp](evidencias/reporte-final/04-atencion-soporte.webp) | Reasignación a soporte a las 18:56:05 y toma del caso a las 18:56:27. |
| [05-solucion.webp](evidencias/reporte-final/05-solucion.webp) | Soporte resolvió ES-298046A4D458 a las 18:56:47. La solución registrada fue «se reinició la PC». |
| [06-inicio-sesion.webp](evidencias/reporte-final/06-inicio-sesion.webp) | Inicio de sesión mediante el dominio de Cloudflare Tunnel. |
| [07-registro.webp](evidencias/reporte-final/07-registro.webp) | Formulario de registro para solicitantes. |
| [08-panel-solicitante.webp](evidencias/reporte-final/08-panel-solicitante.webp) | Panel de erick_02 sin tickets en la consulta inicial. |
| [09-formulario-lab02.webp](evidencias/reporte-final/09-formulario-lab02.webp) | Captura de la solicitud de material para LAB02. |
| [10-folio-lab02.webp](evidencias/reporte-final/10-folio-lab02.webp) | Material LAB02, folio ES-A1790874A1EA de erick_02, abierto y sin asignar. |
| [11-supervision-final.webp](evidencias/reporte-final/11-supervision-final.webp) | Supervisión final con tres tickets, dos pendientes y uno resuelto. |

## Comprobación independiente

Desde la raíz, ejecuta **python tests/audit.py docs/evidencias/carga.json.gz**. Para la gráfica, selecciona op=get y ok=true, agrupa por la parte entera de offset/60 y toma el rango superior de 0.95 por el número de aciertos en cada grupo. Los diez valores en ms son 25.56, 26.52, 20.72, 23.93, 23.56, 24.9, 24.65, 30.65, 29.97, 26.18.

### Fuentes consultables

- [Convocatoria y rúbrica de ESCOM](https://drive.google.com/file/d/1opdtZ1OERtummh9OQcRwmfAEksvAeT6T/view)
- [Proyecto original del equipo](https://github.com/erickvladd/SD/tree/main/proytecto)
- [Código de la revisión analizada](https://github.com/zxeus-gif/mesa-ayuda-sistemas-distribuidos/tree/5b0a720ef99bcfa5d3c1a7c37bf99a05d155622f)
- [PostgreSQL 16, particiones](https://www.postgresql.org/docs/16/ddl-partitioning.html) y [replicación](https://www.postgresql.org/docs/16/warm-standby.html)
- [Kubernetes, HPA](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) y [volúmenes persistentes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Prometheus, histogramas](https://prometheus.io/docs/practices/histograms/)
- [Caddy, reverse_proxy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy)
