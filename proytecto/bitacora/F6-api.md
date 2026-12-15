# F6 · API

Revisión documental del 15 de diciembre de 2026 sobre 5b0a720. [Evidencia y procedencia](../docs/EVIDENCIAS_REPORTE.md).

La consulta de contratos en Linux identificó tres prefijos. El recorrido de Chromium guardó el folio ES-7EE092427D83. La prueba de cierres simultáneos produjo 200 y 409, con una notificación. La lectura de contratos es independiente del flujo ordinario de usuarios.

~~~mermaid
flowchart TD
  Solicitante --> Auth
  Solicitante --> Tickets --> Historial
  Tickets --> Outbox --> Notificaciones
~~~

## Consulta de reproducción

Ejecutar solo en el entorno correspondiente.

~~~powershell
curl.exe -fsS http://localhost:18080/api/tickets/openapi.json
~~~

## Prueba funcional del 14 de diciembre de 2026

Las [once capturas originales](../docs/EVIDENCIAS_REPORTE.md) muestran el acceso por Cloudflare. El folio ES-298046A4D458 pasó de redes a soporte y quedó resuelto. El folio ES-A1790874A1EA de Material LAB02 permaneció abierto. El panel final muestra ambos casos y un tercer ticket pendiente. Las capturas no incluyen la lectura de la bandeja de avisos.
