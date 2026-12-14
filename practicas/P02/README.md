# Práctica 2 — SLA real y SLOs de la mesa de ayuda

**Instituto Politécnico Nacional · ESCOM · Sistemas Distribuidos · Grupo 7CV1 · Equipo 5**  
**Proyecto:** Mesa de ayuda con tickets y notificaciones.  
**Documento base:** *Práctica 2 — Acuerdo de nivel de servicio: análisis de un SLA real y diseño de los SLOs del proyecto* (guía del curso, septiembre de 2026).  
**Última revisión de fuentes oficiales:** 14 de diciembre de 2026. **Estado:** análisis documental / propuesta de diseño; no se declara infraestructura ni monitoreo en producción.

> **Nota de coherencia con el repositorio:** el diseño del proyecto en [`proytecto/docs/F1-arquitectura.md`](../../proytecto/docs/F1-arquitectura.md) propone **AWS Lightsail en us-east-1** con Caddy, FastAPI y PostgreSQL en la misma instancia. Este documento se refiere a esa **mesa de ayuda**, no a una tienda en línea. Las tablas de ELB, EC2, RDS y S3 modelan una **arquitectura futura de referencia**, aún no desplegada, para cumplir el ejercicio de disponibilidad compuesta. No deben confundirse con los componentes incluidos en la cotización del piloto.

## 1. Objetivo y alcance

Investigar contratos SLA de AWS, expresar sus límites y procedimientos de crédito, contrastar la disponibilidad de la instancia del piloto con una posible arquitectura multizona y establecer SLIs/SLOs verificables para el flujo: abrir ticket → consultar folio → resolver → mostrar notificación. Los objetivos de carga y negocio se alinean con el documento existente [`F2-sla-slo.md`](../../proytecto/docs/F2-sla-slo.md).

**Decisión vigente del equipo, según el repositorio:** AWS Lightsail Linux, una instancia de 1 GiB, región Norte de Virginia (`us-east-1`), estimada en **USD 6.862 por 730 h** antes de descuentos/créditos. Es una estimación fechada el 22 de noviembre de 2026, **posterior a la sesión original de P02**; se utiliza como actualización retrospectiva. [CSV original de costos](../../proytecto/docs/costos/P1-Mesa-de-Ayuda.csv). No se infiere que RDS, ALB o S3 estén contratados.

## 2. B1 — Anatomía de los SLA oficiales

Fuentes consultadas **14/12/2026**, con la fecha de última actualización publicada por cada proveedor indicada cuando existe. Los SLA se aplican al servicio contratado, **no garantizan que FastAPI/PostgreSQL estén disponibles** ni compensan pérdidas por operaciones sin terminar.

### Tabla 1. Comparativa contractual

| Servicio / configuración | Compromiso contractual | Definición de indisponibilidad y periodo | Exclusiones relevantes (ver nota) | Escalones de crédito por disponibilidad mensual | Reclamación y remedio | Minutos equivalentes / 30 d |
|---|---:|---|---|---|---|---:|
| **Lightsail Instance** individual (piloto) [L1] | **99.5 %** | Minutos en que la instancia no tiene conectividad externa; ciclo de facturación mensual. | Cliente/configuración; red externa; software o terceros; límites de uso; fuerza mayor. | 99.0–<99.5: 10 %; 95.0–<99.0: 30 %; <95: 100 %. | Caso en AWS Support hasta fin del **segundo ciclo** posterior, IDs/logs/horarios; crédito sujeto a condiciones. | **216.00** |
| **Lightsail** instancias en 2+ AZ [L1] | **99.99 % regional** | Falta simultánea de conectividad de **todas** las instancias incluidas en varias AZ; no equivale a cada instancia individual. | Análogas; la falla de un nodo sin impacto en todos puede no contar. | 99.0–<99.99: 10 %; 95–<99: 30 %; <95: 100 %. | Igual procedimiento del SLA Lightsail. | **4.32** |
| **EC2** individual / 2+ AZ [L2] | **99.5 % / 99.99 %** | Instancia sin conectividad externa; SLA regional requiere condiciones multizona; ciclo mensual. | Fallas del cliente; internet exterior; software/tecnología del cliente; suspensión; fuerza mayor. | Individual o regional: 99–<umbral: 10 %; 95–<99: 30 %; <95: 100 %. | Hasta fin del segundo ciclo; soporte, IDs y logs. | **216.00 / 4.32** |
| **RDS PostgreSQL** Single-AZ / Multi-AZ [L3] | **99.5 % / 99.95 %** | Un minuto indisponible si **todos** los intentos de conexión a DB fallan durante ese minuto. | Sobrecarga / uso indebido; clases micro excluidas; I/O insuficiente; motor; software del cliente; fuerza mayor. | Single: 99–<99.5 10 %, 95–<99 25 %, <95 100 %. Multi: 99–<99.95 10 %, 95–<99 25 %, <95 100 %. | Hasta fin del segundo ciclo; caso, IDs, región y logs. | **216.00 / 21.60** |
| **S3 Standard** [L4] | **99.9 %** (umbral de créditos) | Tasa media de errores internos o `ServiceUnavailable` por intervalo de **5 minutos** en el mes; sin solicitudes en una ventana, tasa 0. | Configuración/acción del cliente; internet externa; tecnología del cliente; suspensión; fuerza mayor. | 99–<99.9: 10 %, 95–<99: 25 %, <95: 100 %. | Hasta fin del segundo ciclo; caso, región, fechas, logs. | **43.20** |
| **Elastic Load Balancing** una AZ / Multi-AZ [L5] | **99.9 % / 99.99 %** | Inaccesibilidad externa del balanceador pese a tener por lo menos un destino sano; minutos en periodo mensual. | VPC/security groups mal configurados; fallas del cliente; no seguir guías; red externa; fuerza mayor. | 99–<99.9 (una AZ) o 99–<99.99 (multizona): 10 %; 95–<99: 30 %, <95: 100 %. | Hasta fin del segundo ciclo; ARN/DNS, registros y caso. | **43.20 / 4.32** |

**Nota de interpretación:** el renglón EC2 resume conjuntamente compromisos de una misma política; el detalle de créditos y exclusiones debe contrastarse con el contrato enlazado. Los «minutos equivalentes» son **(1 − compromiso) × 43 200** y sirven como comparación matemática, pero **no sustituyen** los mecanismos específicos de medición de cada SLA (S3 usa intervalos de 5 minutos). Para S3, 99.9 % es el umbral contractual para el primer crédito de Standard, distinto de su disponibilidad de diseño de 99.99 %.

**Exclusiones identificadas (al menos cuatro):** (1) actos, errores de configuración y omisiones del cliente, (2) falla de red/Internet fuera del límite de responsabilidad del servicio, (3) equipos, software o servicios de terceros, (4) fuerza mayor fuera del control razonable; en RDS se agregan saturación, I/O insuficiente y ciertos tamaños micro. Los créditos no indemnizan la pérdida de productividad de la mesa de ayuda: se aplican a cargos futuros y generalmente constituyen el único remedio contractual; suelen exigir un importe superior a USD 1.

**Cálculo B1 para una factura *hipotética* de USD 100, con disponibilidad medida exactamente 99.0 %:** Lightsail individual 10 % = **USD 10**; EC2 individual 10 % = **USD 10**; RDS Single 10 % = **USD 10**; RDS Multi 10 % = **USD 10**; S3 Standard 10 % = **USD 10**; ELB una AZ 10 % = **USD 10**. En todos se requiere que la falla sea elegible, el reclamo sea aceptado y el importe supere el mínimo aplicable. En la instancia **Lightsail individual** 99.0 % está en el escalón de **10 %**, no de 30 %.

**Región:** los contratos AWS citados indican la **misma tabla contractual general** para `us-east-1` y no fijan aquí un umbral inferior específico para la región de México. No extrapolar esa conclusión a Google Cloud, que sí distingue México en [G1]. **Fechas contractuales publicadas:** Lightsail 20/05/2022; RDS 22/01/2024; S3 28/11/2023; ELB 25/11/2026. La política EC2 se consultó el 14/12/2026. La actualización ELB de noviembre de 2026 y el CSV de noviembre de 2026 son posteriores a la fecha histórica de sesión de esta práctica: **esta entrega se documenta como revisión posterior**.

**Capturas obligatorias pendientes:** abrir y fotografiar páginas oficiales con URL, título y fecha (Lightsail, RDS, S3 y ELB; también EC2 si se analiza), colocarlas en [`evidencias/P02/`](../../evidencias/P02/README.md). No se fabrican capturas de páginas web. Se aportan enlaces verificables y un diagrama/cálculos generados del análisis, pero son evidencia distinta de la fotografía del contrato.

## 3. B2 — Cadena de dependencias y disponibilidad compuesta

### 3.1 Arquitectura real del piloto (según F1)

```mermaid
flowchart TD
    U[Solicitante / agente] -->|HTTPS| W[Caddy]
    subgraph L[AWS Lightsail · us-east-1 · 1 instancia]
      W --> A[FastAPI · tickets/avisos]
      A --> DB[(PostgreSQL · misma VM)]
    end
```

La caída de la VM puede interrumpir **toda** la aplicación, pero el SLA de Lightsail **no cubre automáticamente** fallas de Caddy, bugs de FastAPI ni corrupción de la base. No es válido multiplicar 99.5 % por 99.5 % nuevamente para PostgreSQL local: **no es una instancia RDS separada ni tiene SLA propio**. La capacidad cotizada es USD 6.862/mes, sin redundancia ni balanceador contratado.

### 3.2 Evolución de referencia para simular componentes en serie

![Diagrama de referencia con capas multizona](../../docs/arquitectura/p02_mesa_ayuda_aws.png)

[Fuente editable del diagrama](../../docs/arquitectura/p02_mesa_ayuda_aws.dot) · [Diagrama del piloto](../../docs/arquitectura/p02_piloto_aws.png).

**Supuestos explícitos:** únicamente para comparar las capas en serie de un recorrido *con adjuntos*, se considera ELB → EC2 → RDS → S3. Se supone que todas esas capas son requeridas en cada solicitud y que sus fallas son independientes; los valores son umbrales de SLA, **no probabilidades de disponibilidad observadas ni compromiso contractual del sistema completo**. El piloto actual no necesita S3 para su recorrido mínimo (los adjuntos son fase futura).

### Tabla 2. Disponibilidad compuesta de una arquitectura futura (hipotética)

| Componente | Configuración básica | SLA básico | Configuración reforzada | SLA reforzado | Relación |
|---|---|---:|---|---:|---|
| Entrada HTTP | ALB una AZ | 99.9 % | ALB Multi-AZ | 99.99 % | Serie |
| API | EC2 individual | 99.5 % | EC2 en 2+ AZ | 99.99 % | Serie (cómputo redundante) |
| Base | RDS Single-AZ | 99.5 % | RDS Multi-AZ | 99.95 % | Serie |
| Adjuntos futuros | S3 Standard | 99.9 % | S3 Standard | 99.9 % | Serie |
| **Disponibilidad compuesta** | **0.999 × 0.995 × 0.995 × 0.999** | **98.8046 %** | **0.9999 × 0.9999 × 0.9995 × 0.999** | **99.8301 %** | — |
| **Inactividad matemática / 30 d** | — | **516.42 min** | — | **73.41 min** | — |

La evolución reduciría la inactividad matemática de **516.42** a **73.41 minutos/30 d** (diferencia **443.01 min**). El límite en la cadena reforzada lo pone **S3 Standard (99.9 %)** en este modelo; otros cambios no corrigen por sí solos ese componente.

**Costo de refuerzo:** no es correcto presentar una cifra cerrada, porque la exportación de la Práctica 1 **solo cotiza una instancia Lightsail de USD 6.862**; no incluye EC2, ALB, RDS ni S3. Como piso aritmético de *duplicar únicamente la capacidad Lightsail* 6.862 × 2 = **USD 13.724/mes** (incremento **USD 6.862/mes**), **sin afirmar que eso dé alta disponibilidad funcional ni que cubra un balanceador, base de datos administrada o backups**. Para un presupuesto comparable de la referencia multizona se deberán cotizar, en `us-east-1`, 2×EC2, ALB, RDS Multi-AZ, S3 y transferencias, con uso mensual y almacenamiento definidos. [Registro de hipótesis de costos](../../evidencias/P02/costos_redundancia.md).

**Importante:** si solo se consulta un ticket **sin adjuntos**, no debe incluirse S3 como dependencia estricta: el producto pasa a **0.999 × 0.995 × 0.995 = 98.9035 %** para el modelo básico de tres capas, y no se puede comparar directamente con el modelo de cuatro sin aclarar el flujo.

La hoja reproducible y el script usados para recalcular esta tabla están en [`calculos_disponibilidad.csv`](calculos_disponibilidad.csv) y [`calcular_disponibilidad.py`](calcular_disponibilidad.py). [Gráfica de resultados](../../evidencias/P02/calculos_disponibilidad.png).

## 4. B3 — SLIs, SLOs y presupuesto de error

El documento formal detallado es **[`docs/slo.md`](../../docs/slo.md)**. Se conserva el sentido de los tres objetivos publicados por el equipo en F2: consultas correctas ≥99 % durante prueba, latencia p95 ≤500 ms y avisos a tiempo ≥99 % de las resoluciones confirmadas. Para cumplir la consigna de P02 se propone **además** un SLO operativo de disponibilidad temporal para un futuro despliegue, sin declarar mediciones aún.

### Tabla 3. Objetivos y monitoreo

| Métrica | SLI buenos / válidos | Punto de medición | Ventana | Meta | Presupuesto | Umbral 50 % / 100 % | Herramienta |
|---|---|---|---|---|---|---|---|
| **Disponibilidad temporal de la API (propuesto)** | Minutos con éxito de `GET /health` y lectura válida de folio / minutos programados | Monitor HTTP externo + logs API | 30 días móviles | 99.0 % | 432 min no disponibles | 216 / 432 min | Better Stack/UptimeRobot + logs |
| **Consultas correctas (F2)** | Consultas HTTP 200 con folio correcto / intentos válidos | Cliente de carga + API | Prueba de 10 min, 20 clientes; informes mensuales posteriores | ≥99 % | 1 % de solicitudes, p. ej. 10 errores entre 1 000 | 5/10 errores por cada 1 000 | script de carga + métricas |
| **Latencia de consulta (F2)** | Minutos con tráfico cuyo p95 de consultas correctas ≤500 ms / minutos con tráfico | Cliente medidor/API | 30 días móviles, con prueba inicial de 10 min | ≥95 % de minutos cumplen p95≤500 ms | 2 160 min si los 43 200 tienen tráfico; ajustado al tráfico real | 1 080 / 2 160 min | registros de latencia |
| **Notificación de resolución (F2)** | Resoluciones confirmadas cuyo aviso se visualiza en ≤5 s / resoluciones confirmadas | cliente de verificación + logs de aviso | 100 resoluciones en la prueba; acumulado mensual | ≥99 % | 1 aviso tardío/ausente por cada 100 resoluciones | 0.5/1 aviso por 100 (alertar preventivamente al primer error) | logs/sondeo de bandeja |

**La latencia p95 ≤500 ms y el porcentaje de minutos que lo cumplen son métricas distintas.** La métrica original de F2 no se sustituye: añadimos una medición por minutos útil para un presupuesto en tiempo cuando existe tráfico. Un presupuesto definido por número de intentos **no se transforma automáticamente a minutos**. Las primeras cifras son diseño, no resultados observados.

**Política:** al consumir el 50 % del error budget, revisar métricas, incidentes, latencia y saturación; al 100 %, suspender nuevas funcionalidades, dedicar cambios a confiabilidad y exigir recuperación de al menos 25 % del presupuesto móvil antes de reanudar. Responsable operativo por designar por el equipo. Ver implementación en [SLOs](../../docs/slo.md).

## 5. B4 — Cláusula de SLA propuesto al cliente (simulación de laboratorio)

> Para un servicio de mesa de ayuda con tickets y avisos, el equipo **propondría** un compromiso de **98.5 % de disponibilidad mensual** del punto de acceso público, medido mediante solicitudes válidas de consulta de folio y un monitor HTTP externo; se consideraría indisponible un minuto en el que las pruebas previstas fallaran por causa atribuible a la aplicación/plataforma. Quedarían fuera de cómputo los mantenimientos programados y anunciados con antelación, problemas de los dispositivos o acceso a Internet del solicitante, solicitudes inválidas, fuerza mayor y servicios de terceros fuera de control directo. Si la disponibilidad mensual fuera inferior a 98.5 % pero ≥97 %, se propondría un crédito del 10 % sobre la cuota mensual del servicio; de 95 % a <97 %, 25 %; y por debajo de 95 %, 50 %, con un tope equivalente a la cuota de ese mes. El solicitante documentaría el incidente, horario, folio, mensajes de error y pruebas de red y presentaría el reclamo dentro de **30 días naturales** posteriores al cierre del mes. Esta redacción es **un ejercicio**, no un contrato vigente, no se debe presentar como SLA oficial de AWS y necesitaría acuerdo de todas las partes y revisión legal antes de usarse comercialmente. El objetivo interno de disponibilidad propuesto, 99.0 %, es más exigente que este 98.5 % externo y proporciona margen para detectar fallas antes de incumplirlo.

## 6. Seis preguntas de análisis

### 6.1. Falla no cubierta por el SLA AWS

Si PostgreSQL se queda sin memoria dentro de la VM Lightsail de 1 GiB y FastAPI responde 500, la mesa de ayuda puede estar inutilizable mientras **Lightsail conserva conectividad externa**. AWS puede considerar que su infraestructura sigue disponible y **no reconocer** ese intervalo como caída de Lightsail. Corresponde al **cliente** dimensionar, configurar, actualizar y monitorizar su aplicación y PostgreSQL. El SLI de consultas correctas (folio y HTTP 200) y el monitor extremo a extremo sí detectarían el problema. [L1], [F1].

### 6.2. Ocho horas de caída, crédito y costo operativo

En **30 días = 43 200 min**, 8 h = 480 min. Si fueran 480 minutos elegibles de indisponibilidad **de la instancia Lightsail individual** durante el periodo, se tendría **98.8889 %** de uptime, por debajo de 99 % y encima de 95 %: crédito del **30 %** sobre su factura afectada, conforme a [L1]. Con el costo estimado del CSV de F1 (USD 6.862): **0.30 × 6.862 = USD 2.0586 ≈ USD 2.06**, si hay facturación elegible, reclamo correcto y AWS valida el incidente. La regla de importe mayor a USD 1 se supera en esta hipótesis. La cifra no corresponde a compensación por los tickets no atendidos. Para ilustrar el impacto operativo, **supónganse** 40 tickets retrasados y un sobrecosto interno de USD 3 por ticket: **USD 120**, hipótesis de evaluación, no pérdida observada. Un crédito de USD 2.06 cubre una fracción mínima de esa operación. **El SLA no es un seguro** porque paga créditos de servicio, no daño consecuencial ni productividad. [L1], [F1].

### 6.3. Residencia de datos en México y 99.99 % con Google Cloud

La **guía histórica** afirma que el SLA multizona de Compute Engine en México era **99.95 %**, frente a **99.99 %** en algunas regiones de EE. UU. Sin embargo, al consultar la **versión vigente el 14/12/2026**, la página oficial de Compute Engine **ya no excluye México** del compromiso Premium Tier multizona de **99.99 %**: la excepción que aparece es Estocolmo. Por tanto, **la premisa del enunciado está desactualizada** y no debe reproducirse como hecho actual [G1], [G2]. Para buscar 99.99 % *extremo a extremo* manteniendo datos en México, no basta con dos VMs en la misma región: se requiere evitar fallas comunes, duplicar servicios críticos y verificar la **disponibilidad geográfica real de proveedores/regiones mexicanas**, ofrecer failover independiente y comprobar cumplimiento de residencia de datos en respaldos, logs y soporte. Una arquitectura conceptual es **dos dominios de falla mexicanos independientes** (posiblemente otro proveedor/región, si se demuestra residencia), balanceo con health checks, base replicada con RPO/RTO medidos. Para ilustrar el modelo que planteaba la consigna, **si** se tuvieran dos componentes verdaderamente independientes de 99.95 % cada uno, la fórmula daría **1 − (0.0005)^2 = 99.999975 %**, pero **no constituye SLA contractual conjunto** ni es aplicable a fallas correlacionadas; tampoco hace falta asumir ese umbral antiguo cuando el contrato actual publica 99.99 % multizona Premium Tier para México. **Costo mensual:** no hay cotización de Google Cloud México ni una segunda región mexicana en el CSV de F1, por lo que no se declara un monto inventado; cotizar dos pilas completas con la calculadora de GCP/otro proveedor y comparar contra USD 6.862 del piloto AWS. Es un pendiente **cuantitativo** para nota máxima de esta pregunta.

### 6.4. Por qué el SLO no puede superar el techo compuesto y dos cambios

Si cada solicitud depende de ALB + EC2 + RDS + S3 sin tolerancia a fallas, la disponibilidad de referencia **básica es 98.8046 %** y la reforzada **99.8301 %**. Un SLO mayor que ese techo para el mismo flujo, sin mecanismos adicionales, sería incoherente como promesa defendible bajo el **modelo simplificado**. Dos refuerzos: (1) pasar de EC2 única a réplicas en **2 AZ y un ALB Multi-AZ**, incremento por cuantificar con tarifa de dos instancias y ALB; (2) mover DB a **RDS Multi-AZ**, incremento por cuantificar según clase, GB y backup. La duplicación *mínima aritmética de Lightsail* duplicaría solo la partida existente de **USD 6.862 a 13.724**, sin incluir red y BD. No se confunde este piso con una cotización AWS real completa. Además, para mejorar más allá del 99.9 % que aporta S3 en el recorrido dependiente de objetos sería necesario redefinir el flujo o construir una capa de tolerancia con caches/reintentos; el SLA de S3 no aumenta por suponerlo.

### 6.5. Incidente público de AWS, octubre de 2025

AWS publicó un post-mortem del incidente **19–20 de octubre de 2025, `us-east-1`** [I1]. Describe DNS defectuoso en un endpoint de DynamoDB (23:48–02:40 PDT, aprox. 172 minutos), problemas posteriores en lanzamientos de EC2 y aumento de errores en Network Load Balancer. **Importante:** AWS indica que las **instancias EC2 ya existentes permanecieron saludables**, de modo que no puede deducirse que todas las instancias —ni nuestro proyecto, que no estaba desplegado allí— sufrieran ese mismo downtime. Un problema del servicio de tickets que dependiera de DynamoDB, o un nuevo despliegue que necesitara lanzar instancias, podría sufrir fallas; lo detectaría primero el **SLI de consultas exitosas** o el sondeo externo. **Hipótesis cuantitativa, no medición:** si nuestra aplicación hubiese quedado inaccesible los 172 minutos y usara presupuesto de disponibilidad del 99 % en 30 días (432 min), consumiría **172/432 = 39.81 %**. Para reconocer un crédito contractual se requieren la **medición específica y elegible** del servicio y un reclamo válido; el post-mortem general **no acredita automáticamente** el SLA de Lightsail, EC2 ni RDS para una cuenta concreta.

### 6.6. Primer semana consume 80 % del presupuesto

Con SLO de disponibilidad 99.0 %, el presupuesto mensual es **432 minutos**; 80 % representa **345.6 minutos**, restan **86.4 minutos**. Según la política [SLO](../../docs/slo.md), no desplegaría la nueva función del viernes sin análisis de riesgo, pruebas y autorización del responsable: suspendería cambios que pudieran agravar el incidente, priorizaría corrección de errores, límites de memoria y pruebas de reversión. Aunque el congelamiento obligatorio se activa al 100 %, el consumo anticipado del 80 % en siete días demanda un umbral preventivo y una decisión conservadora documentada.

## 7. Conclusiones

**Solís Alcántara Erick Vladimir — texto para revisión individual.** La comparación de configuraciones permitió observar que una disponibilidad elevada por servicio no garantiza automáticamente la continuidad del sistema completo. La redundancia de cómputo y base de datos reduce las interrupciones estimadas de una cadena, pero obliga a considerar nuevas partidas de costo. Antes de incorporar estos componentes a la mesa de ayuda conviene cotizar el escenario completo y medir qué parte de la falla proviene de la aplicación.

**Centeno Soto Jesús Alberto — texto para revisión individual.** Definir las operaciones válidas y las respuestas correctas fue tan importante como elegir un porcentaje de disponibilidad. Un ticket puede consultarse rápidamente y aun así no mostrar la notificación de resolución. Por eso se proponen indicadores de latencia, exactitud de las consultas y entrega oportuna de avisos, además de una política que permita decidir cuándo detener cambios para corregir fallas.

**Pérez Ángeles Roberto De Asís — texto para revisión individual.** El piloto actual concentra Caddy, FastAPI y PostgreSQL en una sola VM Lightsail, de modo que una caída o una mala configuración puede afectar todo el recorrido del ticket. La propuesta de SLOs es útil como punto de partida para el proyecto, pero su cumplimiento solo podrá afirmarse cuando existan monitoreo y pruebas repetibles. Esta práctica permitió separar una garantía de infraestructura de la experiencia real que recibirá el usuario.

> Los nombres indican integrantes del equipo, **no certifican la autoría individual**. Cada persona debe revisar su reflexión, realizar su aporte genuino y registrar su propio commit para cumplir el requisito docente.

## 8. Uso de IA generativa

Se utilizó un asistente de IA como apoyo de **redacción, estructura de archivos, cálculo reproducible y revisión de documentos públicos** durante una reconstrucción documental de diciembre de 2026. Las cifras contractuales se verificaron mediante URLs oficiales y el análisis está sujeto a revisión por el equipo. La IA **no realizó mediciones de un servicio desplegado ni capturó pantallas de la cuenta AWS del equipo**, y no se atribuyen commits a terceros.

## 9. Tabla de contribución y lista de verificación

| Integrante | Aportación a verificar por la persona | Commit real | Estado |
|---|---|---|---|
| Solís Alcántara Erick Vladimir | Revisar fuentes contractuales y análisis de costos | Su commit, si corresponde | **Pendiente de verificar** |
| Centeno Soto Jesús Alberto | Revisar definición/medición de SLOs y evidencia | Su commit, si corresponde | **Pendiente de verificar** |
| Pérez Ángeles Roberto De Asís | Integrar análisis P02, cálculos y README | Su commit/Pull Request | **Pendiente de registrar** |

- [x] Tabla 1 con 4+ servicios, URLs, fechas y procedimiento de reclamo.
- [x] Tabla 2 compuesta con/sin redundancia, cálculos y diagrama de referencia.
- [x] Tabla 3 con SLOs, SLI, ventanas, presupuestos, umbrales y responsable por definir.
- [x] Cláusula SLA de laboratorio y seis preguntas de análisis.
- [x] Referencias oficiales y declaración de IA.
- [ ] Capturas auténticas de páginas AWS con dirección y fecha, por integrante.
- [ ] Cotización comparable de EC2+ALB+RDS+S3 redundante; no existe en F1.
- [ ] Confirmación de asignaciones/autores y commits genuinos de los integrantes.
- [ ] Habilitar monitoreo real y recopilar métricas; **opcional**: 24 h de uptime público.
- [ ] Registrar medición de SLOs en prácticas posteriores: hoy son **metas de diseño**.

## 10. Referencias

- **[L1]** AWS, *Amazon Lightsail Instance and Block Storage SLA*, actualizado 20 mayo 2022, consultado 14 dic 2026. https://aws.amazon.com/lightsail/sla-lightsail-instances-and-block-storage/
- **[L2]** AWS, *Amazon Compute SLA (EC2)*, consultado 14 dic 2026. https://aws.amazon.com/compute/sla/
- **[L3]** AWS, *Amazon RDS SLA*, actualizado 22 enero 2024, consultado 14 dic 2026. https://aws.amazon.com/rds/sla/
- **[L4]** AWS, *Amazon S3 SLA*, actualizado 28 noviembre 2023, consultado 14 dic 2026. https://aws.amazon.com/s3/sla/
- **[L5]** AWS, *Amazon Elastic Load Balancing SLA*, actualizado 25 noviembre 2026, consultado 14 dic 2026. https://aws.amazon.com/elasticloadbalancing/sla/
- **[G1]** Google Cloud, *Compute Engine SLA vigente*, consultado 14 dic 2026: Premium Tier 99.99 % multizona en regiones excepto Estocolmo. https://cloud.google.com/compute/sla
- **[G2]** Google Cloud, *Compute Engine SLA archivado 18 nov 2024*, antecedente histórico de condiciones especiales de México. https://cloud.google.com/archive/compute/sla-20241118
- **[I1]** AWS, *Summary of the Amazon DynamoDB Service Disruption in us-east-1, October 19–20 2025*. https://aws.amazon.com/message/101925/
- **[F1]** Equipo 5, *F1 · Arquitectura inicial de la mesa de ayuda*. [`proytecto/docs/F1-arquitectura.md`](../../proytecto/docs/F1-arquitectura.md).
- **[F2]** Equipo 5, *F2 · Niveles de servicio de la mesa de ayuda*. [`proytecto/docs/F2-sla-slo.md`](../../proytecto/docs/F2-sla-slo.md).
- Google SRE Workbook, *Implementing SLOs*. https://sre.google/workbook/implementing-slos/


## Anexo de capturas previas: comparación Azure (no sustituyen AWS)

Se incorporaron las **11 imágenes reales** que el alumno presentó en el análisis de SLA de Microsoft Azure. Están en [`evidencias/P02/azure_complementario/`](../../evidencias/P02/azure_complementario/) y su inventario está en [`evidencias/P02/README.md`](../../evidencias/P02/README.md). Estas capturas documentan el proveedor **Azure** y se presentan como **material comparativo adicional**, no como pruebas de los SLA de Lightsail, RDS, S3 o ELB. Para el criterio B1 referido al proyecto AWS, siguen pendientes las capturas oficiales de AWS con URL y fecha.
