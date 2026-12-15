# Estado frente a la convocatoria

| Criterio | Valor | Evidencia y límite |
|---|---:|---|
| Arquitectura F1–F4 | 20 | Diagramas, decisiones y SLO medidos. Partición y streaming reales. Falta validar autoescalado. |
| Seguridad F5 | 15 | Roles, aislamiento, sesiones, HTTPS local y secretos generados. Pendientes IAM de nube, cifrado interno, comprobación de redes en ejecución y presupuesto. |
| Microservicios y observabilidad F7 | 25 | Tres API levantadas en Linux. Manifiestos validados. Pendiente demo de Kubernetes y scraping real de Prometheus. |
| Elasticidad y resiliencia | 15 | Carga directa, reparto con Caddy, pérdida de proceso y recuperación de avisos. Pendientes HPA y eliminación de Pod en vivo. |
| Reporte y bitácora | 10 | Reporte técnico y bitácora de esta implementación. Faltan aportaciones individuales verificadas del resto del equipo. |
| Exposición | 10 | Pendiente presentación personal y respuestas. |
| Entregas oportunas | 5 | Sin evidencia de fechas de entrega. No se atribuyen puntos. |

F6 se comprobó con OpenAPI y HTTP desde Caddy. Falta ejecutar el contenedor. No se creó infraestructura de nube. La evaluación corresponde al profesor.

## Guion de 12 minutos

Dedica un minuto al problema, dos al recorrido desde cuatro pestañas, dos a la transacción y el aviso pendiente, dos a particiones y lectura de la réplica, dos al balanceo y recuperación, dos a métricas y SLO y uno a costos, limitaciones y uso de IA. Si el clúster no está operativo, decláralo expresamente. Para preguntas individuales prepara por qué una réplica asíncrona puede ir atrasada, cómo evita duplicados la clave de folio y qué diferencia una solicitud correcta de una meramente rápida.
