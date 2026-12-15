# F3 · Datos

Revisión documental del 15 de diciembre de 2026 sobre 5b0a720. [Evidencia y procedencia](../docs/EVIDENCIAS_REPORTE.md).

El registro nativo distingue primario y secundario por pg_is_in_recovery(). Las sumas coinciden para 6 tickets, 22 eventos y 4 avisos. Las particiones h0 y h1 contienen 7 y 15 filas. Windows registró 2 y 0 según el responsable. El PVC enlazado en p5 acredita la reserva de 2 GiB. El reinicio con lectura posterior se documentó en Linux.

~~~mermaid
flowchart TD
  History --> H0 & H1
  Primario -->|WAL| Secundario
~~~

## Consulta de reproducción

Ejecutar solo en el entorno correspondiente.

~~~sql
SELECT tableoid::regclass, count(*) FROM history GROUP BY 1;
~~~
