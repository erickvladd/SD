# F4 · Balanceo

Revisión documental del 15 de diciembre de 2026 sobre 5b0a720. [Evidencia y procedencia](../docs/EVIDENCIAS_REPORTE.md).

El banco Linux envió veinte consultas de salud y observó diez por proceso. Después de detener 8104 y esperar tres segundos se observaron veinte respuestas en 8102. El operador comunicó tickets 2/2 en Kind. El HPA de 2 a 5 réplicas con objetivo de 60 % no aporta una serie de escalado.

~~~mermaid
flowchart TD
  Caddy --> Tickets & Alternate
  Tickets & Alternate --> PostgreSQL
~~~

## Consulta de reproducción

Usar en el banco de dos destinos, con BASE apuntando a la entrada de prueba.

~~~powershell
python tests/balance.py 2
~~~
