# Práctica 04. Comparación de proveedores de servicios en la nube

**Instituto Politécnico Nacional · Escuela Superior de Cómputo**  
Ingeniería en Sistemas Computacionales · Sistemas Distribuidos

| Dato | Información |
|---|---|
| Equipo | 5 |
| Integrantes | Jesús Alberto Centeno Soto, Roberto de Asís Pérez Ángeles y Erick Vladimir Solís Alcántara |
| Grupo | 7CV1 |
| Profesor | Rodrigo Ojeda Santillán |
| Fecha | 8 de diciembre de 2026 |

## Contenido

- [Introducción](#introducción)
- [Actividad 1. Equivalencia de servicios](#actividad-1-equivalencia-de-servicios)
- [Actividad 2. Estimación de costos](#actividad-2-estimación-de-costos)
- [Actividad 3. Disponibilidad y SLA](#actividad-3-disponibilidad-y-sla)
- [Actividad 4. Regiones y latencia](#actividad-4-regiones-y-latencia)
- [Actividad 5. Plan de migración y ensayo](#actividad-5-plan-de-migración-y-ensayo)
- [Conclusiones del equipo](#conclusiones-del-equipo)
- [Referencias](#referencias)

## Introducción

Una aplicación web puede operar en dos nubes con la misma cantidad de memoria y procesadores y, aun así, tener costos y tiempos de respuesta distintos. En esta práctica comparamos Amazon Web Services (AWS) y Microsoft Azure para determinar qué diferencias pesan en una decisión de despliegue en México.

El escenario combina una máquina virtual Linux disponible todo el mes, una base de datos MySQL administrada, almacenamiento de objetos, balanceo y salida a internet. El precio procede de estimaciones de las calculadoras y la latencia de pruebas ejecutadas desde la conexión del equipo. Estas mediciones permiten interpretar por separado el presupuesto, la distancia al usuario y la disponibilidad contractual.

### Objetivo

Comparar los servicios equivalentes de AWS y Azure, calcular el costo mensual de una arquitectura web y evaluar cómo cambian el presupuesto y el tiempo de respuesta al elegir una región o comprometer el consumo durante un año. Aplicar los resultados al diseño de una migración para una empresa mexicana.

Se fijó una carga de referencia de 730 horas de cómputo, 100 GB de objetos y 500 GB de salida mensual. Se compararon servicios por función y se registraron las diferencias de capacidad o modalidad que afectan la interpretación. Para el análisis regional se usó Virginia como referencia estadounidense.

## Actividad 1. Equivalencia de servicios

Tabla 1. Equivalencias y criterio de selección para la aplicación web. Los importes en USD corresponden a la carga cotizada cuando existe una medición. En las demás categorías se indica qué consumo determina el precio.

| Categoría | AWS | Azure | Elección para el caso |
| --- | --- | --- | --- |
| VM general | EC2 t3.large. Cómputo: 63.80/mes. | Virtual Machines B2as v2. Cómputo: 60.37/mes. | Azure por costo bajo demanda para 2 vCPU y 8 GB. |
| Funciones | Lambda. Solicitudes y GB-segundo; eventos de S3. | Functions. Ejecuciones y memoria-tiempo en consumo; disparadores de Blob. | Azure para procesar documentos al cargarlos en Blob. |
| Objetos | S3 One Zone-IA. 100 GB: 1.05/mes en la estimación. | Blob Storage LRS. 100 GB y operaciones configuradas: 14.44/mes. | S3 para copias reproducibles con acceso infrecuente. |
| BD relacional | RDS for MySQL. Instancia y volumen: 57.90/mes. | MySQL Flexible Server. Cómputo y almacenamiento: 57.13/mes. | Azure por costo y proximidad al servidor web elegido. |
| BD NoSQL | DynamoDB. Lecturas, escrituras y GB; modo bajo demanda. | Cosmos DB. Unidades de solicitud y GB; particionado por clave. | DynamoDB para eventos de demanda irregular con acceso por clave. |
| Kubernetes | EKS. Plano de control por hora, nodos y discos aparte. | AKS. Nivel Free sin cargo de administración; nodos y discos facturables. | AKS Free para enseñanza y pruebas. |
| CDN | CloudFront. Plan o consumo de transferencia y solicitudes. | Front Door. Tarifa base más solicitudes y transferencia. | CloudFront para distribuir imágenes desde S3. |
| DNS | Route 53. Desde 0.50 por zona/mes más consultas. | Azure DNS. Cargo por zona y volumen de consultas. | Azure DNS para administrar dominio y permisos con el mismo equipo. |
| IA por API | Amazon Bedrock. Tokens por modelo; selección entre familias. | Microsoft Foundry. Tokens por modelo o capacidad aprovisionada. | Bedrock para probar varios modelos bajo una API común. |
| Observabilidad | CloudWatch. Métricas, registros y consultas según consumo. | Azure Monitor. Ingesta y retención de registros; consultas KQL. | Azure Monitor para correlacionar solicitudes, errores y dependencias. |

### Catálogo, integración y acceso gratuito

Amplitud. AWS ofrece el catálogo más amplio según el panorama de la guía. Las diez categorías evaluadas tienen equivalentes en ambos proveedores. Para la aplicación, la disponibilidad regional de una familia de VM o de un motor concreto pesa más que el número global de productos.

Integración. Elegimos Azure para trabajar con GitHub y Microsoft 365. Un flujo de GitHub Actions puede desplegar con identidad federada y Microsoft Entra ID centraliza el acceso del equipo. Esto reduce el número de credenciales permanentes que habría que administrar.

Capa gratuita. AWS anuncia hasta 200 USD para cuentas nuevas elegibles, con un plan gratuito de hasta seis meses. Azure for Students ofrece 100 USD durante doce meses a estudiantes elegibles. AWS ofrece mayor crédito potencial; para un proyecto distribuido a lo largo del ciclo escolar preferimos el plazo de Azure (Amazon Web Services, Free Tier; Microsoft, Azure for Students).

## Actividad 2. Estimación de costos

Presupuesto mensual para México Central en USD, antes de impuestos y sin descontar créditos educativos. La VM objetivo tiene 2 vCPU y 8 GB; la base de datos objetivo, 2 vCPU, 4 GB y 20 GB de almacenamiento.

| Componente | AWS (USD) | Azure (USD) |
| --- | ---: | ---: |
| VM Linux y disco SSD | 68.00 | 65.65 |
| 100 GB de objetos | 1.05 | 14.44 |
| MySQL administrado | 57.90 | 57.13 |
| 500 GB de salida a internet | 45.00 | 32.00 |
| Balanceador | 21.45 | 20.75 |
| Total mensual | 193.40 | 189.97 |
| Total anual estimado¹ | 2,320.80 | 2,279.64 |

¹ Anualización uniforme del total mensual redondeado, multiplicado por doce. El disco de AWS es de 50 GB y cuesta 4.20 USD; Azure usa el escalón de 64 GiB, con 5.28 USD adicionales al cómputo. Los importes de objetos incluyen las opciones y operaciones de cada estimación. El balanceador de aplicación de AWS y el balanceador estándar de Azure difieren en sus funciones; el segundo resulta suficiente para el balanceo básico solicitado.

Azure reduce el presupuesto en 3.43 USD mensuales, equivalentes a 41.16 USD anuales. La diferencia de 13 USD en salida a internet compensa buena parte de la ventaja de S3 en almacenamiento. Mover una aplicación existente para ahorrar únicamente 41.16 USD al año difícilmente cubriría las pruebas y el trabajo de migración.

![Fig. 2.1. AWS México Central. Ocho líneas de uso suman 193.40 USD mensuales.](../../evidencias/P04/P04_A2_AWS_Mexico.png)

*Fig. 2.1. AWS México Central. Ocho líneas de uso suman 193.40 USD mensuales.*

![Fig. 2.2. Azure México Central. Los cinco componentes suman 189.97 USD mensuales.](../../evidencias/P04/P04_A2_Azure_Mexico.png)

*Fig. 2.2. Azure México Central. Los cinco componentes suman 189.97 USD mensuales.*

### Reserva estándar de EC2 a doce meses

Con 730 horas mensuales, el cómputo de la t3.large pasa de 63.80 a 40.00 USD al mes con cero pago inicial: 765.60 frente a 480.00 USD al año. Sustituir solo ese renglón da 193.40 − 63.80 + 40.00 = 169.60 USD/mes para toda la arquitectura. El gasto anual proyectado es 2,035.20 USD y el ahorro frente a AWS bajo demanda es 285.60 USD. El compromiso requiere prever un año de uso sostenido.

![Fig. 2.3. Resumen de EC2 en México Central. La estimación seleccionada asciende a 480.00 USD por doce meses.](../../evidencias/P04/P04_A2_AWS_Reserva_1Anio_Resumen.png)

*Fig. 2.3. Resumen de EC2 en México Central. La estimación seleccionada asciende a 480.00 USD por doce meses.*

## Actividad 3. Disponibilidad y SLA

Un acuerdo de nivel de servicio (SLA) establece la métrica, el periodo de evaluación y las condiciones de compensación. Para dimensionar el tiempo equivalente utilizamos un año de 365 días y un mes de 30 días. La disponibilidad se expresa como fracción A. Tiempo de inactividad = minutos del periodo × (1 − A).

| SLA | Disponibilidad anual (h) | Inactividad anual (min) | Inactividad en 30 días (min) |
| --- | ---: | ---: | ---: |
| 99 % | 8,672.4 | 5,256 | 432 |
| 99.9 % | 8,751.24 | 525.6 | 43.2 |
| 99.95 % | 8,755.62 | 262.8 | 21.6 |
| 99.99 % | 8,759.124 | 52.56 | 4.32 |
| 99.999 % | 8,759.9124 | 5.256 | 0.432 |

Ejemplo. Para 99.9 %, 365 × 24 × 60 × 0.001 = 525.6 minutos al año, equivalentes a 8.76 horas. El cálculo anual expresa una equivalencia matemática; el proveedor evalúa el cumplimiento según el ciclo y la definición de su contrato.

### a) Configuración y dominios de falla

En el escenario de la guía, una VM individual con HDD estándar tiene un compromiso de 95 %. Una falla del host o una interrupción de almacenamiento puede dejar sin servicio a la única instancia. Azure documenta 99.99 % de conectividad a por lo menos una VM cuando dos o más instancias se distribuyen en dos o más zonas de la misma región. Para acercar el servicio completo a ese objetivo se requieren balanceo con sondas, capacidad de reserva y datos con conmutación probada. AWS distingue también entre su SLA individual de EC2 de 99.5 % y el regional de 99.99 % sujeto a despliegue multizona (Amazon Web Services, Amazon Compute SLA; Microsoft, Overview of virtual machines).

### b) Impacto financiero

Con ingresos uniformes de 10,000 USD/h y pérdida total mientras el sitio está caído, 99.9 % representa una exposición anual de 87,600 USD. Para 99.99 % serían 0.876 h × 10,000 = 8,760 USD. Los 78,840 USD de diferencia son un umbral para evaluar redundancia. La decisión depende del costo adicional, la probabilidad de agotar ese margen y las ventas recuperables después de la interrupción.

### c) Incidente de CrowdStrike, julio de 2024

El 19 de julio, una actualización de contenido de Falcon provocó fallas de arranque en sistemas Windows con el agente afectado, incluidas VM en Azure y equipos locales. Replicar el mismo agente en dos zonas mantiene una dependencia común. Conviene escalonar las actualizaciones donde el producto lo permita, comprobar el arranque con un grupo piloto y ensayar la recuperación mediante acceso al disco desde una máquina auxiliar (Microsoft, 2024).

### d) Garantías de rendimiento

OCI distingue entre disponibilidad y cumplimiento de métricas de rendimiento para servicios cubiertos. En el cierre diario de inventario, un volumen puede estar accesible y aun así tardar demasiado en procesar escrituras. Importan las operaciones por segundo, el tamaño del volumen y la configuración contratada. La empresa debe contrastar el umbral aplicable con la carga real del cierre (Oracle, s. f.).

## Actividad 4. Regiones y latencia

Seleccionamos la región mexicana en las consolas y medimos el tiempo de respuesta hacia México y Virginia desde la conexión del equipo. Los porcentajes usan Virginia como referencia: (latencia a Virginia − latencia a México) / latencia a Virginia × 100.

| Proveedor | México | Virginia | Diferencia | Reducción |
| --- | ---: | ---: | ---: | ---: |
| AWS | 19 ms | 83 ms | 64 ms | 77.1 % |
| Azure | 13 ms | 69 ms | 56 ms | 81.2 % |

La menor latencia regional reduce la espera acumulada de operaciones secuenciales. Tres intercambios dependientes con la diferencia observada en Azure sumarían aproximadamente 168 ms adicionales en Virginia, antes de considerar procesamiento. En control industrial remoto con un presupuesto de reacción de 40 ms, una sola ida y vuelta de 69 ms agotaría el margen. Un juego competitivo con un presupuesto de red de 50 ms también lo rebasaría. Estos ejemplos dependen del objetivo de cada aplicación.

Ubicar las cargas en Querétaro permite seleccionar una región nacional para los datos principales. El equipo debe verificar dónde quedan réplicas, respaldos y registros, quién puede acceder y desde qué jurisdicción. Además, alojar varios proveedores en la misma zona geográfica puede exponerlos al mismo incidente regional. Las mediciones reflejan una conexión y un momento específicos.

### Selección de regiones

![Fig. 4.1. Azure muestra Mexico Central seleccionada en el catálogo de regiones.](../../evidencias/P04/P04_A4_Azure_Regiones.png)

*Fig. 4.1. Azure muestra Mexico Central seleccionada en el catálogo de regiones.*

![Fig. 4.2. Consola de EC2 con México (Central) activa y Norte de Virginia entre las regiones disponibles.](../../evidencias/P04/P04_A4_AWS_Regiones.png)

*Fig. 4.2. Consola de EC2 con México (Central) activa y Norte de Virginia entre las regiones disponibles.*

### Pruebas de latencia

![Fig. 4.3. Azure. La prueba registró 13 ms hacia Querétaro y 69 ms hacia Virginia.](../../evidencias/P04/P04_A4_Azure_Latencia.png)

*Fig. 4.3. Azure. La prueba registró 13 ms hacia Querétaro y 69 ms hacia Virginia.*

![Fig. 4.4. AWS. La prueba registró 19 ms hacia México y 83 ms hacia Norte de Virginia.](../../evidencias/P04/P04_A4_AWS_Latencia.png)

*Fig. 4.4. AWS. La prueba registró 19 ms hacia México y 83 ms hacia Norte de Virginia.*

## Actividad 5. Plan de migración y ensayo

La empresa tiene 200 empleados y recibe 50,000 visitas diarias. Las 7 R permiten conservar (retain), retirar (retire), trasladar sin cambios mayores (rehost), trasladar la plataforma completa (relocate), ajustar la plataforma (replatform), sustituir el producto (repurchase) o rediseñar la aplicación (refactor). Se elige una estrategia por sistema según sus dependencias.

| Sistema | Estrategia y destino | Ejecución y verificación |
| --- | --- | --- |
| Apache, PHP/Laravel | Rehost en VM Linux de Azure | Inventariar extensiones, certificados y tareas con Azure Migrate. Replicar la VM; validar sesiones, un pedido completo y latencia antes del cambio de DNS. |
| MySQL 5.7, 100 GB | Replatform a MySQL Flexible Server | Probar una versión soportada con una copia. Validar modos SQL, índices y conectores; detener escrituras para el corte y conciliar totales. |
| Archivos, 2 TB | Replatform a Azure Files | Usar Azure File Sync para sincronizar por etapas. Verificar permisos SMB, conteo de documentos y apertura desde una sucursal. |
| Exchange Server | Repurchase con Exchange Online | Migrar buzones piloto y después por lotes. Probar flujo entrante y saliente, calendarios y delegaciones antes del cambio de registros de correo. |
| Inventario VB6 | Retain temporalmente en la red local | Aislar el sistema y restringir accesos. Documentar componentes y formatos. Ensayar la exportación de existencias y su conciliación antes de sustituirlo. |

Elegimos Azure por la integración del directorio y correo, la región mexicana con 13 ms observados y el menor costo bajo demanda del escenario inicial. El acceso a archivos y a correo puede asignarse por grupos; los usuarios conservan un proceso común de alta y baja. Se prueba capacidad en horario pico: 50,000 visitas/día equivalen a 0.58 visitas/s en promedio, pero ese dato no dimensiona las consultas de una campaña.

### Presupuesto de planeación y riesgos

Partimos de los 189.97 USD/mes de la calculadora Azure. Para retail sustituimos el renglón de objetos por archivos compartidos y ampliamos la BD. Tomamos 2,048 GiB de archivos a un supuesto de 0.06 USD/GiB-mes y 80 GiB adicionales de BD a 0.14 USD/GiB-mes. Se presupuestan 200 buzones a 4 USD/mes por usuario como referencia comercial de Exchange Online Plan 1, con compromiso anual. La contratación local y las licencias existentes pueden modificar ese importe.

Presupuesto aproximado: 189.97 − 14.44 + 122.88 + 11.20 + 800.00 = 1,109.61 USD/mes. Es una proyección a partir de la calculadora, con supuestos unitarios para el incremento, antes de impuestos. Falta caracterizar operaciones SMB, respaldos, conectividad privada, redundancia adicional y operación local de VB6 para fijar un precio de producción. Se conservan como hipótesis los 500 GB de salida de la práctica.

Riesgo 1. Una diferencia de versión o colación en MySQL podría alterar importes o consultas. Mitigación: restaurar una copia, ejecutar pedidos y devoluciones, comparar totales por tienda y autorizar el corte solo tras la conciliación. 

Riesgo 2. Una ACL de archivos o un conector de VB6 podría fallar tras cambiar identidades. Mitigación: probar con usuarios de caja y almacén, registrar dependencias y mantener una ventana de reversión con las escrituras controladas.

### Ensayo integrador

Para nuestro proyecto de titulación elegiríamos Azure si el sistema conserva las necesidades de la mesa de ayuda que hemos trabajado en el curso. El estudiante debe poder registrar una incidencia, adjuntar evidencia y consultar su folio; el personal de soporte necesita recuperar el historial y registrar la solución. Esta arquitectura permite aprender sobre identidad, persistencia y despliegue con un producto que podemos probar desde la primera iteración. La medición de trece milisegundos hacia Querétaro nos da una referencia inicial para las pruebas. La experiencia final dependerá también del tiempo que tarde el sistema en consultar la base y mostrar el resultado.

El programa para estudiantes influye en esa elección porque permite repartir el trabajo durante un ciclo escolar. Usaríamos el crédito para las pruebas que realmente necesiten infraestructura compartida. La compilación, las pruebas unitarias y una parte del desarrollo de la base seguirían en los equipos del laboratorio. Antes de cada demostración revisaríamos el consumo acumulado y registraríamos el costo de mantener el entorno activo un día más. Así podríamos explicar cuánto cuesta atender un conjunto de solicitudes y qué recurso conviene apagar entre sesiones. También aprenderíamos a detectar gastos que persisten aunque el servidor de aplicación esté detenido.

La curva de aprendizaje mejora cuando el equipo parte de herramientas conocidas. Con GitHub podríamos revisar cada cambio antes de desplegarlo y conservar la versión exacta que se evaluó. La integración con el directorio ayudaría a separar a los usuarios de prueba de los administradores. Una certificación inicial como Azure Fundamentals serviría para ordenar conceptos de responsabilidad compartida, regiones y facturación. Para demostrar competencia técnica acompañaríamos esa preparación con evidencia reproducible: una recuperación de respaldo, una prueba de carga y una explicación de las decisiones que tomamos al interpretar ambos resultados.

### Regiones mexicanas y estrategia de adopción

Las regiones de Querétaro acercan la infraestructura a organizaciones que atienden usuarios en México. Para un egresado de Ingeniería en Sistemas Computacionales, esto abre trabajo en migraciones, redes, administración de identidades, operación y control de costos. Una empresa que mueve su inventario requiere a alguien que conozca las bases de datos y que pueda verificar después del corte que las existencias siguen cuadrando por sucursal. El mercado también valora poder explicar decisiones a personas de otras áreas. Para un comercio, traducir minutos de indisponibilidad en pedidos retrasados resulta más informativo que enumerar servicios del catálogo.

Una estrategia con varios proveedores puede funcionar en una empresa mediana cuando cada servicio adicional resuelve una necesidad medible. Por ejemplo, un equipo puede alojar su aplicación en Azure y conservar un respaldo cifrado en otro proveedor si ya verificó que sabe restaurarlo. Antes de contratarlo tendría que calcular el costo de extraer los datos, custodiar claves, vigilar accesos y ejecutar un simulacro periódico. Mantener dos aplicaciones de ventas activas a la vez exige mucho más: coordinar escrituras, replicar identidades y explicar qué sucede con un pedido si se interrumpe el enlace durante el pago.

Por eso iniciaríamos el proyecto en una región mexicana y concentraríamos las primeras pruebas en la recuperación y la calidad del servicio. Conservaríamos formatos de exportación documentados y dependencias fáciles de reproducir. Al finalizar el semestre tendríamos datos para decidir si incorporar otra nube reduce un riesgo importante o eleva el esfuerzo operativo por encima del beneficio. Ese criterio se puede defender ante un comité académico y también ante una empresa que debe sostener la solución con personal y presupuesto limitados.

## Conclusiones del equipo

### Solís Alcántara Erick Vladimir

Al comparar la misma carga mensual, encontramos una diferencia de apenas 3.43 USD entre proveedores bajo demanda. La composición del gasto explica el resultado: AWS estimó un costo menor por el almacenamiento de objetos, mientras Azure estimó 13 USD menos por los 500 GB de salida. El cambio con mayor efecto fue reservar el cómputo de EC2 por doce meses. Con las demás partidas constantes, el total proyectado de AWS pasó de 193.40 a 169.60 USD al mes. Para el equipo, ese compromiso tiene sentido si la instancia conserva un uso estable durante el año. En un piloto cuyo tamaño aún cambia, la flexibilidad también tiene valor económico.

### Centeno Soto Jesús Alberto

Las pruebas desde nuestra conexión mostraron diferencias regionales medibles. En AWS, el tiempo de respuesta disminuyó de 83 a 19 ms al pasar de Virginia a México; en Azure bajó de 69 a 13 ms. La elección de región influye especialmente cuando una acción del usuario requiere varias comunicaciones consecutivas con el servidor. Para validar una aplicación real repetiríamos estas mediciones desde las sucursales, durante horas de alta demanda y junto con los tiempos de consulta de la base de datos. De ese modo podríamos distinguir el retraso del enlace del que introduce el procesamiento de cada pedido.

### Pérez Ángeles Roberto De Asís

La disponibilidad de una aplicación depende de su diseño completo. Distribuir las máquinas entre zonas protege ante una falla localizada, pero una base de datos única o una actualización defectuosa en todas las réplicas aún puede detener las ventas. En el caso de retail propusimos validar por separado la migración del correo, las consultas MySQL y los permisos sobre archivos, y conservar temporalmente el inventario VB6 mientras se documentan sus dependencias. La aceptación del cambio debería basarse en operaciones verificables: registrar una venta, recuperar un documento y restablecer el servicio conservando el historial de transacciones.

## Referencias

- [Amazon Web Services. (s. f.). Amazon Compute Service Level Agreement.](https://aws.amazon.com/compute/sla/)

- [Amazon Web Services. (s. f.). AWS Free Tier.](https://aws.amazon.com/free/)

- [Amazon Web Services. (s. f.). AWS Pricing Calculator.](https://calculator.aws/)

- [Amazon Web Services. (s. f.). Amazon Route 53 pricing.](https://aws.amazon.com/route53/pricing/)

- [Microsoft. (2024, 19 de julio). Recovery options for Azure Virtual Machines (VM) affected by CrowdStrike Falcon agent.](https://techcommunity.microsoft.com/blog/azurecompute/recovery-options-for-azure-virtual-machines-vm-affected-by-crowdstrike-falcon-ag/4196798)

- [Microsoft. (s. f.). Azure Files pricing.](https://azure.microsoft.com/en-us/pricing/details/storage/files/)

- [Microsoft. (s. f.). Azure for Students.](https://azure.microsoft.com/en-us/free/students/)

- [Microsoft. (s. f.). Azure pricing calculator.](https://azure.microsoft.com/en-us/pricing/calculator/)

- [Microsoft. (s. f.). Exchange Online plans and pricing.](https://www.microsoft.com/en-us/microsoft-365/exchange/exchange-online-business-plans-and-pricing)

- [Microsoft. (s. f.). Overview of virtual machines in Azure.](https://learn.microsoft.com/azure/virtual-machines/overview)

- [Oracle. (s. f.). Oracle Cloud Infrastructure service level agreements.](https://www.oracle.com/cloud/sla/)
