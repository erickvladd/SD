# Mesa de Ayuda para Laboratorios de ESCOM

Instituto Politécnico Nacional  
Escuela Superior de Cómputo  
Sistemas Distribuidos  
Reporte final del proyecto integrador  
Grupo 7CV1   /   Equipo 5   /   Semestre 27/1  
15 de diciembre de 2026  


---

## Resumen ejecutivo · De la incidencia a la solución

Una computadora sin conexión puede interrumpir una práctica. Cuando el aviso se transmite de palabra, el estudiante pierde la referencia del incidente y dos técnicos pueden atender el mismo equipo. La Mesa de Ayuda conserva el folio, la ubicación, los responsables y la solución en un expediente consultable.

### Introducción y propósito

El objetivo general fue implementar una mesa de ayuda distribuida para los laboratorios de ESCOM que permitiera seguir un incidente hasta su resolución, aun cuando el proceso encargado de notificar tuviera una interrupción.

Los objetivos específicos fueron limitar el acceso según la responsabilidad de cada usuario, conservar el historial de cada transición y medir la consulta de folios y la entrega de avisos bajo carga. El despliegue por etapas permitió estudiar por separado el almacenamiento, el balanceo y la operación de los servicios.

### Usuarios y decisiones operativas

| Usuario | Responsabilidad |
|---|---|
| Estudiante o docente | Registra un incidente y consulta sus propios folios y avisos. |
| Coordinador | Asigna y reasigna, revisa pendientes y suspende el acceso de agentes. |
| Agente | Acepta casos asignados, guarda avances y documenta la solución. |

### Alcance de la evidencia

El ensayo Linux registró 11 814 consultas correctas y 100 avisos dentro del plazo. Las capturas de acceso remoto documentan dos folios distintos. Las cifras de infraestructura de Compose y Kind proceden del informe del operador. La captura móvil pertenece al ensayo Linux.




---

## F1   /   Arquitectura · Responsabilidades y despliegue

La propuesta del equipo eligió infraestructura como servicio en AWS Lightsail. Una instancia Linux reunía Caddy, FastAPI y PostgreSQL. El proveedor administraría el hardware y la virtualización. El equipo se haría cargo del sistema operativo, certificados, actualizaciones y respaldos. Concentrar los componentes simplificaba el piloto y dejaba un único punto de falla.

### Arquitectura implementada

~~~mermaid
flowchart TD
  Navegador --> Caddy
  Caddy --> Auth & Tickets & Notifications
  Auth & Tickets & Notifications --> PostgreSQL
~~~

*Figura 1. Enrutamiento de las solicitudes y acceso de cada servicio a PostgreSQL.*

La interfaz HTML y CSS utiliza JavaScript para enviar solicitudes REST al mismo origen. Caddy entrega los archivos estáticos, retira el prefijo de cada API y reenvía la petición al servicio correspondiente. En la instalación comunicada, Cloudflare Tunnel proporciona acceso remoto a Compose por el origen local 18080. Kind conserva una entrada independiente en 18081.

### Contrato entre procesos

Las tres API usan la misma imagen Python con un proceso FastAPI elegido por configuración. Pydantic valida las entradas y psycopg ejecuta consultas parametrizadas. SQL versionado permite revisar directamente los permisos, particiones y restricciones de integridad.

Una base compartida permite confirmar el cierre y su evento de aviso en la misma transacción. A cambio, los cambios del esquema requieren coordinación y una caída del primario afecta a los tres servicios. El historial de Git conserva las decisiones y permite contrastar la implementación con la propuesta original.




---

## F2   /   Objetivos de servicio · Medición desde el cliente

Un SLI es una medida observada. Un SLO establece el umbral de aceptación para esa medida. El equipo definió objetivos de laboratorio. Un SLA contractual también tendría que fijar periodos de cobertura, exclusiones y consecuencias de incumplimiento.

### Protocolo y resultados de Linux

El 14 de diciembre de 2026, veinte solicitantes ficticios consultaron folios propios. Se descartaron 60 segundos de calentamiento y se midieron 600 segundos. Cada lector esperaba un segundo entre respuestas y nuevas consultas. Generador y servicios compartían equipo y se comunicaban directamente, sin pasar por Caddy.

| Indicador | Objetivo y observación |
|---|---|
| Latencia de aciertos | Máximo 500 ms en p95. Se obtuvieron 25.93 ms. |
| HTTP 200 y folio correcto | Al menos 99 %. Se observaron 11 814 aciertos de 11 814. |
| Aviso al destinatario | Al menos 99 % en cinco segundos. Se observaron 100 de 100. |

~~~mermaid
xychart-beta
    x-axis [1,2,3,4,5,6,7,8,9,10]
    y-axis "p95 (ms)" 0 --> 35
    bar [25.56,26.52,20.72,23.93,23.56,24.9,24.65,30.65,29.97,26.18]
~~~

*Figura 2. Percentil 95 por minuto en milisegundos, recalculado desde carga.json.gz.*

El percentil global corresponde a la posición 11 224 de las duraciones ordenadas. Se obtuvo sobre todos los aciertos, sin promediar los percentiles por minuto. En paralelo se inició una resolución cada seis segundos. Los 197 sondeos de bandeja se contabilizaron aparte para evitar inflar el total de lecturas.




---

## F3   /   Datos · Partición, réplica y persistencia

El historial crece con cada avance de un caso. La migración 001.sql define history con PARTITION BY HASH (folio). PostgreSQL aplica una función de dispersión y usa el resto de la división entre dos para elegir h0 o h1. Los cambios del mismo folio quedan juntos y la clave primaria combina folio e identificador.

### Dos conjuntos de datos independientes

| Fuente | Distribución observada |
|---|---|
| Windows, según el operador | h0 con 2 filas y h1 con 0 filas. |
| Linux, laboratorio.txt | h0 con 7 filas y h1 con 15, tanto en primario como en réplica. |

Dos filas pueden corresponder al mismo folio o a folios con el mismo resto. Una partición vacía es compatible con la regla de distribución. En Linux el plan EXPLAIN para ES-TEST solo accedió a h0. La poda evita explorar la otra partición para esa igualdad. La muestra no cuantifica una mejora general de rendimiento.

### Replicación física de PostgreSQL 16

El banco Linux tomó una copia base con pg_basebackup y continuó aplicando el registro de escritura anticipada (WAL). La vista pg_stat_replication indicó streaming y async. La función pg_is_in_recovery() devolvió falso en el primario y verdadero en el secundario.

Se compararon 6 tickets, 22 cambios y 4 avisos mediante sumas de control de filas ordenadas. Los tres valores coincidieron. Una réplica asíncrona puede quedar retrasada y el ensayo no incluyó promoción automática.

### Almacenamiento de Kind

El operador registró db 1/1, Service ClusterIP, PVC pgdata de 2 GiB en estado Bound y Job migrate completo 1/1. El enlace demuestra asignación de almacenamiento. La recuperación de un folio tras reiniciar PostgreSQL se verificó en Linux, para ES-1ACB75C29332.




---

## F4   /   Resiliencia · Reparto de carga y elasticidad

En Compose, Caddy alterna los destinos tickets y alternate mediante round robin. Las comprobaciones activas consultan /health cada dos segundos. La cabecera X-Instance identifica el proceso que respondió y permite comprobar el reparto sin depender de lo que muestre la interfaz.

### Dos series de solicitudes de salud

| Serie de Linux | Respuestas por instancia |
|---|---|
| Ambas disponibles | api-8102 recibió 10 y api-8104 recibió 10. Total de 20 HTTP 200. |
| Después de detener 8104 | api-8102 respondió las 20 solicitudes con HTTP 200. |

Reparto inicial 10 + 10. Tras la parada 20 + 0.

*Figura 3. Reparto de 20 respuestas por serie en el ensayo nativo con Caddy.*

La primera serie distribuyó la carga al 50 % por destino. En la segunda se esperaron tres segundos tras detener un proceso. El resultado acredita servicio después de la detección. No mide cuántas solicitudes pudieron fallar durante esa ventana. El responsable comunicó también un reparto 10/10 en Compose.

### Escalado previsto en Kubernetes

El Deployment de tickets se observó con dos réplicas listas según el operador. El Service distribuye conexiones entre Pods disponibles. La afinidad de sesión resulta innecesaria porque las API consultan el mismo registro de sesiones.

El manifiesto autoscaling/v2 declara de dos a cinco réplicas, objetivo de CPU del 60 % respecto de la solicitud y estabilización de descenso de 60 segundos. La etapa PrepararApps deja el HPA y Metrics Server para una prueba independiente. Dos Pods listos no demuestran un cambio automático de capacidad.




---

## F5   /   Seguridad · Identidad y mínimo privilegio

El registro público crea únicamente cuentas solicitantes. La API deriva la contraseña con scrypt y una sal aleatoria. Al iniciar sesión emite un token opaco y almacena su resumen con vencimiento a ocho horas. La interfaz mantiene el token en memoria. Cerrar sesión elimina el registro y suspender un agente invalida sus sesiones.

### Permisos por servicio

| Rol SQL | Acceso definido en services/init.py |
|---|---|
| auth | Lee, inserta y actualiza usuarios. Gestiona las sesiones. |
| tickets | Consulta identidad y sesiones, actualiza tickets, añade historial e inserta eventos en outbox. |
| notifications | Lee identidad y sesiones, actualiza eventos y registra avisos. No modifica tickets. |

En la verificación de Windows comunicada por el responsable, ninguno de estos tres roles tenía privilegios de superusuario, creación de bases, creación de roles o replicación. El script asigna permisos diferenciados. Para comprobar los atributos efectivos se requiere consultar pg_roles en la instancia correspondiente.

### Redes y aislamiento

Compose conecta web a edge y backend, auth a backend y storage y db únicamente a storage. El operador reportó conectividad a PostgreSQL desde storage y ausencia de respuesta desde edge tanto por nombre como por IP. La prueba por IP permite separar la falta de resolución DNS de la falta de conectividad.

### Transporte y secretos

El operador obtuvo HTTP 200 en https://localhost:8443/api/auth/health con la autoridad local de Caddy y --ssl-revoke-best-effort. Esta opción admite que la información de revocación no esté disponible. El operador confirmó la exclusión de .env y certificados .crt de Git. Los Secret de Kubernetes separan valores sensibles de los manifiestos. El cifrado en reposo depende del clúster y la aplicación efectiva de NetworkPolicy depende del componente de red.




---

## F6   /   API REST · Contrato y reglas de negocio

Caddy enruta las peticiones por prefijo. FastAPI publica /docs y /openapi.json bajo cada uno. En el ensayo Linux se leyeron los tres contratos por medio del proxy. El cliente web usa el mismo contrato para operar sin entrar en Swagger.

### Operaciones principales

| Servicio | Método, ruta relativa y efecto |
|---|---|
| /api/auth | POST /register crea la cuenta. POST /login inicia sesión y DELETE /session la revoca. |
| Coordinación en auth | GET /agents lista agentes. PATCH /agents/{name} modifica el indicador active. |
| /api/tickets | POST /cases crea el folio. GET /cases filtra por identidad y GET /cases/{folio} incluye el historial. |
| Transiciones en tickets | PATCH /cases/{folio} acepta asignar, tomar, avance o resolver según el rol y el estado previo. |
| /api/notifications | GET /inbox devuelve los avisos de la identidad autenticada. |

### Validación y respuestas

El título admite de 3 a 100 caracteres, la ubicación de 2 a 80 y la descripción de 5 a 2 000. El modelo rechaza campos adicionales. Las altas devuelven 201 y las consultas satisfactorias 200. Una sesión inválida produce 401 y un rol sin permiso, 403. El servidor devuelve 404 para un folio ajeno y evita confirmar su existencia.

Una transición incompatible produce 409. Los datos inválidos generan 422. Ante una excepción interna gestionada por el middleware se devuelve 503. Durante la prueba de concurrencia dos cierres del mismo folio produjeron un éxito y un conflicto. El bloqueo de fila serializa la validación y evita una segunda solución.

### Visibilidad de la actividad

Un coordinador puede reasignar el caso a otro agente activo. La transición regresa a Asignado y conserva el historial anterior. El agente que dejó de ser responsable pierde acceso al detalle.




---

## F6   /   Experiencia de usuario · Un folio de principio a fin

![Folio resuelto](evidencias/reporte-final/movil.png)

*Figura 4. Folio ES-7EE092427D83 en Chromium, banco Linux.*

### Reporte desde el laboratorio

La prueba automatizada con Chromium usó una ventana de 390 píxeles de ancho. El solicitante registró una computadora sin conexión en el laboratorio 4. La API devolvió el folio ES-7EE092427D83 y guardó la primera entrada del historial.

### Atención del caso

La coordinación seleccionó al agente soporte. Al tomar el caso, el agente llevó el estado de Asignado a En atención. La pantalla conserva fecha, responsable y transición para que el solicitante conozca el recorrido completo.

### Resolución y aviso

El agente documentó el restablecimiento de la conexión. El estudiante abrió Avisos y recuperó el detalle de la solución. La prueba también verificó que el folio no figuraba en la bandeja de otro solicitante.

La captura y la línea de Chromium de laboratorio.txt comparten el mismo identificador. Esta correspondencia permite relacionar la observación visual con el resultado automatizado.




---

## F6   /   Acceso remoto por Cloudflare · Dos solicitudes, dos resultados

El 14 de diciembre de 2026, el panel pasó de dos casos pendientes a tres casos en total, dos pendientes y uno resuelto. El historial permite seguir cada solicitud por su folio.

![Reasignación a soporte a las 18:56:05 y toma del caso a las 18:56:27.](evidencias/reporte-final/04-atencion-soporte.webp)

*Figura 5. Reasignación a soporte a las 18:56:05 y toma del caso a las 18:56:27.*

![Soporte resolvió ES-298046A4D458 a las 18:56:47. La solución registrada fue «se reinició la PC».](evidencias/reporte-final/05-solucion.webp)

*Figura 6. Soporte resolvió ES-298046A4D458 a las 18:56:47. La solución registrada fue «se reinició la PC».*

![Material LAB02, folio ES-A1790874A1EA de erick_02, abierto y sin asignar.](evidencias/reporte-final/10-folio-lab02.webp)

*Figura 7. Material LAB02, folio ES-A1790874A1EA de erick_02, abierto y sin asignar.*

[Consultar las once capturas](EVIDENCIAS_REPORTE.md).


---

## F7   /   Microservicios · Kubernetes en el clúster p5

El responsable informó que la instalación de Kind se ejecutó en el namespace mesa del clúster p5, separada de la aplicación expuesta mediante Cloudflare. La rama incorpora el procedimiento por etapas. Los valores siguientes corresponden al registro comunicado de la sesión de Windows.

### Estado observado por el operador

| Deployment | Réplicas listas y función |
|---|---|
| auth | 1/1. Registro, credenciales y sesiones. |
| tickets | 2/2. Gestión de incidencias y cambios de estado. |
| notifications | 1/1. Consumo de eventos y consulta de avisos. |
| web | 1/1. Entrada Caddy e interfaz. |
| prometheus | 1/1. Recopilación de métricas. |
| db | 1/1. PostgreSQL 16 sobre el volumen reclamado. |

Un Pod agrupa la ejecución de un componente. El Deployment mantiene su número deseado de réplicas y el Service da un nombre estable a los destinos disponibles. Los nueve Services corresponden a las seis funciones anteriores y tres servicios sin IP de clúster para descubrir las réplicas de API desde Prometheus.

### Secuencia de verificación

El operador registró la carga de mesa-api:local y mesa-web:local y la aceptación de manifiestos mediante kubectl apply --dry-run=server. Esta validación consulta al servidor sin persistir los objetos. Después informó la finalización de migrate y la disponibilidad de los seis Deployments.

El reenvío de svc/web desde el puerto 18081 al 8080 permitió abrir la interfaz y consultar /health de auth, tickets y notifications. Compose siguió en 18080. Las respuestas de salud prueban disponibilidad básica. El flujo integral instrumentado en el navegador corresponde al banco Linux.




---

## F7   /   Observabilidad · Qué mide Prometheus

El middleware registra en JSON el servicio, la plantilla de ruta, el código HTTP y la duración. Un histograma expone observaciones acumuladas sin convertir cada folio en una etiqueta. La sonda /live comprueba la respuesta del proceso y /health consulta PostgreSQL. Una aplicación puede seguir viva mientras su dependencia deja de responder.

### Lecturas de Docker Compose

El operador comunicó cuatro destinos con estado up. Son auth, notifications y los dos procesos de tickets. La agrupación por servicio reúne las dos instancias de tickets bajo la misma etiqueta. Los valores siguientes se mantienen separados de las mediciones del clúster.

| Servicio | Solicitudes acumuladas y latencia p95 |
|---|---|
| auth | 3 739 solicitudes · 41.48 ms |
| tickets | 30 341 solicitudes · 74.30 ms |
| notifications | 3 725 solicitudes · 39.72 ms |

### Interpretación

Tickets reunió 30 341 de las 37 805 solicitudes registradas, aproximadamente 80.3 %. Esta proporción describe la mezcla observada. Los contadores incluyen tráfico técnico y no se documentó una ventana común para convertir los acumulados en solicitudes por segundo.

El p95 de 74.30 ms agrupa operaciones del servicio según la consulta del monitor. El de 25.93 ms corresponde exclusivamente a consultas correctas de folios propios desde el cliente Linux. Cambian el punto de medición, la selección de rutas y el entorno. Restar ambos valores no permite aislar el costo de Caddy ni de Kubernetes.

### Diagnóstico operativo

Un destino up indica que Prometheus pudo leer su exposición de métricas. Si los avisos se retrasan pese a esa señal, conviene cruzar la antigüedad de eventos pendientes con los errores de notifications. El estado Ready de Prometheus en Kind tampoco establece que sus objetivos estén activos.




---

## Análisis experimental · Consistencia frente a fallos

El caso más sensible ocurre cuando se confirma una solución mientras el servicio de avisos está detenido. Para evitar perder la obligación de notificar, el servicio de tickets actualiza la solución, añade el historial y crea un registro de outbox en la misma transacción.

~~~mermaid
flowchart TD
  Cierre --> Solución & Historial & Outbox
  Outbox --> Consumidor --> Aviso
~~~

*Figura 8. Dos transacciones independientes conservan el compromiso de entrega.*

El consumidor selecciona lotes de hasta 50 eventos mediante FOR UPDATE SKIP LOCKED. Así omite filas reservadas por otro trabajador. El marcado de entrega y la inserción en notices se confirman juntos. Si la operación falla se revierten ambas escrituras y el consumidor vuelve a intentarlo.

### Evidencia del ensayo Linux

| Prueba | Resultado observado |
|---|---|
| Consumidor detenido | ES-F089A0F63658 permaneció con delivered falso. Al reiniciar el consumidor se recuperó el aviso. |
| Reinicio de la base | El caso ES-1ACB75C29332 conservó la solución al volver a consultar PostgreSQL. |
| Dos cierres simultáneos | Un solo cierre confirmado y un aviso para el propietario. |

La clave única por folio es apropiada porque el sistema admite un solo cierre. Si se permitiera reabrir tickets, habría que identificar cada evento de resolución por separado. De lo contrario, el mecanismo de deduplicación descartaría un aviso legítimo.

La evidencia demuestra recuperación de procesos en un equipo compartido. No se simuló pérdida total del host, promoción del secundario ni reemplazo de un Pod bajo carga en p5.




---

## Evaluación económica y académica · Costos y conclusiones

### Presupuesto frente a gasto observado

| Concepto | Alcance económico |
|---|---|
| Piloto F1 | Lightsail Linux de 1 GB en Virginia del Norte, 730 horas. Estimación original de USD 6.862 mensuales. |
| Aviso presupuestal | Referencia de USD 5. La estimación lo supera en USD 1.86 al redondear a centavos. |
| Gasto real | Sin factura ni estado de consumo que permita establecer un importe pagado. |

La cifra del piloto cubría una instancia. El despliegue local de Kind comparte CPU y memoria de Docker Desktop. Trasladarlo a nube requeriría dimensionar la base, los procesos de API, el monitoreo, la transferencia y los respaldos. La referencia de presupuesto no acredita por sí sola el envío de una alerta.

### Conclusiones

La mesa de ayuda convirtió el reporte informal en un expediente con responsables, estados y solución. El folio enlaza la experiencia del estudiante con el registro de base de datos. La transacción de cierre hizo posible recuperar un aviso incluso cuando el consumidor estaba fuera de servicio.

Los tres objetivos de F2 se alcanzaron en la corrida nativa. La división de veinte respuestas y la recuperación del consumidor aportan evidencia complementaria de resiliencia. El laboratorio p5 comunicado por el operador muestra cómo separar la entrada web y los servicios de la instalación en Compose. La capacidad de escalar automáticamente exige observar cambios de réplicas y CPU en la misma serie temporal.

### Declaración de uso de inteligencia artificial

ChatGPT y Codex apoyaron el desarrollo, la automatización de pruebas, la redacción y la generación del PDF. Para esta edición se recalcularon los indicadores de Linux desde las muestras y se cotejaron las afirmaciones con el código. Se revisaron once capturas de la interfaz. Las mediciones de infraestructura de Windows conservan su atribución al operador.




---

## Trazabilidad · Contribuciones y referencias

### Contribuciones documentadas

| Participante | Alcance de la atribución |
|---|---|
| Roberto de Asis Pérez Ángeles | Definición del encargo y comunicación de resultados de Windows, Compose y Kind. Cuenta del proyecto zxeus-gif. |
| Erick Vladimir Solís Alcántara | Integrante identificado en el README de proytecto y titular de erickvladd/SD, repositorio de referencia del equipo. |
| Equipo 5 | Propuesta, arquitectura inicial y objetivos F2 conservados en el repositorio compartido. Sin reparto individual adicional acreditado. |

Los commits de la cuenta conectada incluyen trabajo asistido por Codex. El historial acredita cambios publicados y no permite establecer porcentajes de participación. Las prácticas de virtualización y SLA del repositorio compartido se distinguen del código de la mesa de ayuda.

### Referencias y material de reproducción

[1] ESCOM-IPN. Proyecto integrador en la nube. Convocatoria y rúbrica del grupo 7CV1, semestre 27/1. Documento de dos páginas.

[2] Equipo 5. Repositorio erickvladd/SD, carpeta proytecto. Propuesta, bitácora 01-arranque, F1-arquitectura y F2-sla-slo.

[3] Mesa de Ayuda. Revisión 5b0a720 de la rama feature/verificacion-f3-f5-f7-kind. Servicios, migraciones, pruebas y guía de ejecución Windows.

[4] Registro experimental del 14 de diciembre. docs/evidencias/laboratorio.txt, resumen.txt, carga.json.gz y movil.png. Informe anterior en docs/Reporte.pdf.

[5] PostgreSQL 16. Table Partitioning y Log-Shipping Standby Servers. Kubernetes. Deployments, Persistent Volumes y Horizontal Pod Autoscaling. Prometheus. Histograms and summaries.

El índice EVIDENCIAS_REPORTE.md identifica archivos, comandos consultables y vínculos técnicos para reproducir la revisión.


### Fuentes consultables

- [Convocatoria y rúbrica de ESCOM](https://drive.google.com/file/d/1opdtZ1OERtummh9OQcRwmfAEksvAeT6T/view)
- [Proyecto original del equipo](https://github.com/erickvladd/SD/tree/main/proytecto)
- [Código de la revisión analizada](https://github.com/zxeus-gif/mesa-ayuda-sistemas-distribuidos/tree/5b0a720ef99bcfa5d3c1a7c37bf99a05d155622f)
- [PostgreSQL 16, particiones](https://www.postgresql.org/docs/16/ddl-partitioning.html) y [replicación](https://www.postgresql.org/docs/16/warm-standby.html)
- [Kubernetes, HPA](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) y [volúmenes persistentes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Prometheus, histogramas](https://prometheus.io/docs/practices/histograms/)
- [Caddy, reverse_proxy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy)
