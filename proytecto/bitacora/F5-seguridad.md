# F5 · Seguridad

Revisión documental del 15 de diciembre de 2026 sobre 5b0a720. [Evidencia y procedencia](../docs/EVIDENCIAS_REPORTE.md).

El banco Linux rechazó lectura ajena, sesión ausente y asignación por agente. Windows informó roles SQL sin atributos administrativos, conectividad desde storage y ausencia de respuesta desde edge. El 200 de HTTPS usó autoridad local y revocación tolerante. La existencia de NetworkPolicy requiere contrastar su aplicación con el CNI.

~~~mermaid
flowchart TD
  Edge --> Web --> Backend --> API --> Storage --> DB
~~~

## Consulta de reproducción

Las dos primeras instrucciones son de consola. La última se consulta en PostgreSQL.

~~~text
git check-ignore .env
git ls-files -- .env
SELECT rolname,rolsuper,rolcreatedb,rolcreaterole,rolreplication FROM pg_roles WHERE rolname IN ('auth','tickets','notifications');
~~~
