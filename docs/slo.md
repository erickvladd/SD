# P02 — SLOs medibles de la mesa de ayuda (propuesta de diseño)

**Equipo 5 · Sistemas Distribuidos · ESCOM · Revisado el 14/12/2026**  
**Vinculación:** [README P02](../practicas/P02/README.md), [F2 del proyecto](../proytecto/docs/F2-sla-slo.md), [arquitectura F1](../proytecto/docs/F1-arquitectura.md).

> **Alcance:** ninguno de los valores representa una medición real o una garantía contractual vigente. El equipo conserva sus tres metas originales de F2; aquí se formalizan sus denominadores, ventanas, alertas y responsables pendientes de designación. El piloto de F1 usa una sola VM Lightsail, por lo que su SLA de infraestructura no garantiza disponibilidad de la API ni de PostgreSQL.

## Reglas comunes de medición

- **Eventos válidos:** solicitudes autenticadas con sintaxis correcta y tickets propios existentes; se separan errores 4xx atribuibles al usuario, health checks y tráfico de pruebas de carga. Los errores 5xx, timeouts y errores de red sí cuentan como fallos.
- **Buen evento de consulta:** HTTP 200, folio solicitado, contenido coherente y duración medida de principio a fin; un resultado 200 con folio equivocado no es bueno.
- **Fuentes:** Caddy (HTTP, latencia, códigos), FastAPI (resultado de negocio, autorización y duración), PostgreSQL (errores, saturación), cliente sintético externo (disponibilidad observada).
- **Responsables:** asignar un integrante titular y suplente del equipo antes del despliegue; **no se inventan asignaciones**.
- **Ventanas:** los tres indicadores de F2 se demuestran en una prueba de 10 minutos con 20 clientes y 100 resoluciones confirmadas; en producción se reportarían en ventanas móviles de 30 días. Un objetivo de latencia de prueba no equivale por sí solo a un compromiso mensual.

## SLO-00 — Disponibilidad temporal de la API (adición para la P02)

- **Servicio:** entrada pública HTTP(S) de la mesa de ayuda, flujo de consultar ticket propio.
- **SLI (definición):** `minutos con al menos una consulta sintética válida exitosa / minutos programados de servicio × 100`. El monitor también valida el contenido de una respuesta con credenciales de prueba resguardadas.
- **Implementación:** monitor externo cada minuto contra cuenta/folio de pruebas sin datos reales, con conexión y HTTP validados. No incluir mantenimiento planificado anunciado y aprobado en ventana de medición; reportar exclusiones por separado.
- **Objetivo:** **≥ 99.0 %** de minutos disponibles (propuesta), ventana móvil de 30 días.
- **Presupuesto:** `(1 − .990) × 43 200 = 432 minutos` de indisponibilidad en 30 días (si todos los minutos son medibles).
- **Alertas:** revisar al consumir 50 % = 216 min; detener despliegues funcionales y abrir incidente al 100 % = 432 min. Disparar alerta inmediata si hay 3 sondas consecutivas fallidas, antes del límite mensual.
- **Responsable:** designación pendiente, registrarlo con cada medición.
- **Advertencia:** SLA Lightsail 99.5 % para conexión de su VM **no equivale** a este SLO de aplicación: la API puede fallar por software aunque la VM no pierda conectividad.

## SLO-01 — Consultas correctas de tickets (meta existente F2)

- **Servicio:** `GET /tickets/{folio}` (ruta exacta a confirmar en implementación).
- **SLI:** `consultas válidas con HTTP 200 y folio correcto / todas las consultas válidas iniciadas × 100`.
- **Objetivo:** **≥ 99 %** de consultas correctas en la prueba de carga y meta operativa al expandir a 30 días.
- **Ventana inicial:** 20 clientes concurrentes durante 10 min tras 1 min de calentamiento. Registrar total de intentos válidos, timeouts, código HTTP, folio correcto y duración.
- **Presupuesto de error:** **1 % del volumen de consultas válidas**; si N=1000, máximo **10 consultas fallidas** (umbral preventivo 5). Este presupuesto está basado en **eventos**, no minutos; sería incorrecto reportarlo como 432 min sin definir antes una métrica temporal separada.
- **Alertas:** 50 % del presupuesto consumido: investigar; 100 %: congelar funciones nuevas.
- **Herramienta:** cliente de carga + trazas de FastAPI y registros de Caddy.
- **Responsable:** pendiente de designar por el equipo.

## SLO-02 — Latencia p95 de consulta (meta existente F2)

- **SLI:** percentil 95 de tiempos completos de consultas válidas y correctas (en el cliente), calculado ordenando valores y eligiendo posición `ceil(0.95 × N)`; reportar también las consultas erróneas por separado.
- **Objetivo:** **p95 ≤ 500 ms** en la prueba de 10 min con 20 clientes concurrentes.
- **Meta complementaria mensual:** ≥ 95 % de minutos con tráfico cumplen `p95 ≤ 500 ms`; no sustituye la meta original por consulta.
- **Presupuesto temporal complementario:** si hubiera tráfico en los 43 200 minutos de 30 días, `(1−.95) × 43 200 = 2 160` minutos que excedan p95. Con tráfico en M minutos reales, el presupuesto es `0.05 × M` y NO se cuentan minutos sin peticiones como éxitos.
- **Alertas:** a 50 % de minutos de violación admisibles y al 100 %. Además alerta instantánea si p95 supera 500 ms en 5 ventanas con tráfico consecutivas.
- **Responsable:** pendiente de designar.

## SLO-03 — Avisos de resolución visibles en ≤ 5 segundos (meta existente F2)

- **SLI:** `resoluciones confirmadas cuyo aviso aparece en bandeja del solicitante correcto en ≤5 s / todas las resoluciones confirmadas × 100`.
- **Objetivo:** **≥ 99.0 %**; al menos 99 de una muestra de 100 confirmaciones.
- **Ventana inicial:** durante la prueba, resolver 100 tickets ficticios, sondear bandeja cada 500 ms y medir desde confirmación hasta primera lectura del aviso con reloj monotónico.
- **Presupuesto:** **1 aviso tardío o ausente por cada 100 resoluciones confirmadas**. Avisos son eventos y no pueden transformarse en minutos de caída sin un modelo de llegadas adicional.
- **Alertas:** si la muestra es 100, investigar desde el primer evento tardío y congelar nuevas funciones al superar el presupuesto de 1 caso. En ventanas grandes, avisar al 0.5 % de errores y escalar al 1 %.
- **Responsable:** pendiente de designar.

## Política del presupuesto de error

1. Al consumir **50 %**, revisar gráficas, errores 5xx, límites de CPU/RAM, consultas PostgreSQL y despliegues recientes; documentar hallazgos en bitácora.
2. Al alcanzar **80 % durante la primera semana**, suspender cambios de alto riesgo y requerir revisión del plan de despliegue del viernes.
3. Al consumir **100 %**, congelar nuevas funcionalidades, priorizar correcciones de fallas, seguridad, latencia y restauración; reactivar después de recuperar al menos 25 % del presupuesto móvil y aprobarlo el responsable designado.
4. Registrar cada cambio en Git, ticket de incidente, hora, causa, corrección y verificación con el cliente de pruebas.
5. Si no existe despliegue público, **no se informa porcentaje real de uptime**: documentar «pendiente de instrumentación».

## Ejecución de prueba acordada en F2

1. Registrar commit, región, versión, URL del servidor y usuario de prueba (sin credenciales en el repositorio).
2. Crear 20 solicitantes ficticios y 100 tickets de prueba; calentar 1 min, medir 10 min con 20 clientes.
3. Un cliente sondea el flujo de avisos de 100 resoluciones confirmadas en intervalos de 500 ms hasta 5 s.
4. Generar CSV por intento sin datos personales: `timestamp_utc,operacion,folio_ficticio,http_status,latencia_ms,exito,observacion`.
5. Calcular p95 y proporciones; anexar evidencia y revisar presupuesto. Estos resultados son **pendientes**, no se simulan.

## Trazabilidad

El documento de F2 existente se conserva **sin modificar** para no sustituir decisiones del equipo. Este archivo es el desglose formal de la Práctica 2 y se enlaza desde [`docs/fase2.md`](fase2.md).
