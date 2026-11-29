# Fase 2 · Decisiones sobre niveles de servicio

**Equipo 5 · Mesa de ayuda**

Definimos tres metas para el piloto: consultar un folio con p95 de hasta 500 ms, responder correctamente al menos al 99 % de las consultas válidas y mostrar al menos el 99 % de los avisos de resolución en cinco segundos. Seleccionamos estas operaciones porque representan la experiencia del solicitante antes y después de que soporte atienda su caso.

Acordamos como escenario de evaluación 20 clientes concurrentes durante 10 minutos y una muestra de 100 resoluciones confirmadas. Los errores y tiempos de espera se registrarán aunque el servidor no devuelva respuesta. Las mediciones quedan pendientes hasta contar con una implementación ejecutable.

**Decisión de costo:** conservamos la estimación de F1 y proponemos un equipo del laboratorio como generador de carga.

**Siguiente fase:** implementar el flujo mínimo de tickets y avisos y demostrar en F3 cómo se distribuyen y replican sus datos.

[Objetivos, diagrama y protocolo de medición](../docs/F2-sla-slo.md)
