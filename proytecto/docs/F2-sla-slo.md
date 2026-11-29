# F2 · Niveles de servicio de la mesa de ayuda

**Equipo 5 · Sistemas Distribuidos · 7CV1**  
**Hito programado F1–F2:** 29 de septiembre de 2026.

## Alcance del acuerdo

Proponemos estos objetivos internos para el piloto de la mesa de ayuda. Cubren lo que experimentan el solicitante al consultar un folio y el agente al resolverlo. El equipo será responsable de ejecutar la prueba, registrar incumplimientos y repetirla después de las correcciones. Un SLI es el indicador observado; el SLO fija su meta. Un SLA formal requeriría acordar con los usuarios horarios, alcance y consecuencias. En esta fase se proponen SLO para el laboratorio, sin garantía contractual de disponibilidad mensual.

## Objetivos y criterios de aceptación

| Operación | Indicador (SLI) | Objetivo (SLO) | Cómo se decide |
|---|---|---|---|
| Consultar un ticket propio | Percentil 95 del tiempo de respuesta de las consultas correctas, desde el envío hasta recibir el cuerpo completo | p95 ≤ 500 ms | Ordenar las duraciones y tomar la de posición ⌈0.95 × N⌉, contando desde 1. |
| Atender consultas válidas | Consultas que devuelven HTTP 200 y el folio solicitado / total de consultas válidas iniciadas | ≥ 99 % durante la prueba | Los errores de red, las respuestas incorrectas y los tiempos de espera agotados cuentan como fallas. |
| Mostrar la notificación de resolución | Resoluciones cuyo aviso aparece en la bandeja del usuario correcto dentro de 5 s / resoluciones confirmadas | ≥ 99 % | Medir desde la confirmación de la resolución hasta la primera lectura del aviso asociado al folio. Un aviso ausente o tardío cuenta como falla. |

La latencia y la tasa de éxito se evalúan juntas: responder rápido a unas cuantas consultas sería insuficiente si el resto falla. Con 100 resoluciones confirmadas, al menos 99 deben producir un aviso visible a tiempo.

## Prueba reproducible propuesta

1. Desplegar la arquitectura de [F1](F1-arquitectura.md). Registrar commit, configuración del servidor, ubicación del cliente y hora. Crear 20 solicitantes de prueba con folios propios y preparar 100 tickets distintos para resolver con un agente autorizado.
2. Calentar el sistema durante un minuto y excluir ese minuto de las mediciones. Ejecutar 20 clientes concurrentes durante 10 minutos. Cada cliente consulta un ticket propio, espera la respuesta o un límite de 5 segundos, espera otro segundo y repite. Registrar cada intento y dejar terminar los iniciados antes del corte.
3. Durante esos mismos 10 minutos, iniciar una resolución cada 6 segundos. Desde el cliente de prueba, registrar el instante de confirmación y consultar la bandeja del solicitante cada 500 ms hasta detectar el aviso o alcanzar 5 segundos. Terminar la observación del último ticket aunque cierre la ventana de carga. Usar el mismo reloj monotónico para ambos instantes.
4. Guardar las lecturas de folios y los sondeos de bandeja como operaciones distintas. Registrar los intentos de resolución fallidos por separado. Para evaluar el tercer objetivo se requieren 100 resoluciones confirmadas; con menos, documentar la muestra y repetir la prueba.
5. Conservar los datos de prueba sin credenciales: hora, operación, identificador ficticio, estado, duración y resultado. Calcular los tres indicadores, comparar con la tabla y anotar el primer cuello de botella si alguno incumple.

## Diagrama de medición

```mermaid
flowchart TD
    L["20 clientes de consulta"] -->|"leer folio"| W["Entrada HTTPS"]
    A["Cliente de verificación"] -->|"resolver y sondear bandeja"| W
    W --> API["API de tickets y avisos"]
    API --> DB[("PostgreSQL")]
    L -->|"duración y aciertos"| M["Registro de la prueba"]
    A -->|"tiempo hasta aviso"| M
```

## Costos y evidencia

Se mantiene la configuración cotizada en F1: una instancia Lightsail de 1 GB a **USD 6.86 estimados por 730 h**, antes de créditos. Para la prueba proponemos generar la carga desde un equipo del laboratorio. [Exportación de la calculadora](costos/P1-Mesa-de-Ayuda.csv)

| Evidencia que registraremos al ejecutar la prueba | Resultado observado |
|---|---|
| Total de consultas, aciertos, errores y tiempos agotados | Pendiente de ejecución |
| p95 de consulta y porcentaje de éxito | Pendiente de ejecución |
| Resoluciones intentadas, confirmadas, avisos a tiempo y tardíos o ausentes | Pendiente de ejecución |

Para la exposición: mostraremos primero el recorrido de un ticket en F1, después explicaremos qué significa el p95 y finalmente cómo la prueba detectaría que un ticket quedó resuelto pero su solicitante nunca recibió el aviso.
