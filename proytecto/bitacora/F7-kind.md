# F7 · Kind

Revisión documental del 15 de diciembre de 2026 sobre 5b0a720. [Evidencia y procedencia](../docs/EVIDENCIAS_REPORTE.md).

El operador informó seis Deployments disponibles en mesa, nueve Services, migrate completo y pgdata Bound. El acceso en 18081 mantuvo Compose en 18080. Los cuatro destinos up y los p95 de 41.48, 74.30 y 39.72 ms para auth, tickets y notifications pertenecen a Compose. La salud de Kind no prueba el scraping del clúster.

~~~mermaid
flowchart TD
  Web --> Auth & Tickets & Notifications
  Auth & Tickets & Notifications --> DB --> PVC
  Prometheus --> Auth & Tickets & Notifications
~~~

## Consulta de reproducción

Ejecutar solo en el entorno correspondiente.

~~~powershell
kubectl --context kind-p5 -n mesa get deploy,pods,svc,pvc,jobs
~~~
