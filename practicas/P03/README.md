# Práctica 3. Modelos de servicio y modelos de despliegue en la nube (Edición 2025)

**Instituto Politécnico Nacional · Escuela Superior de Cómputo**
Ingeniería en Sistemas Computacionales · Academia de Sistemas Distribuidos

| | |
|---|---|
| **Materia** | Sistemas Distribuidos |
| **Alumnos** | Jesus Alberto Centeno Soto<br>Erik Vladimir Solís Alcántara<br>Roberto de Asís Pérez Ángeles |
| **Grupo** | 7CV1 |
| **Plan** | 2020 |
| **Fecha** | 27/10/26 |

## Contenido

- [Actividad 1. Investigación y mapa conceptual de los modelos de servicio](#actividad-1-investigación-y-mapa-conceptual-de-los-modelos-de-servicio)
- [Actividad 2. Análisis comparativo de modelos de despliegue](#actividad-2-análisis-comparativo-de-modelos-de-despliegue)
- [Actividad 3. Exploración práctica de proveedores cloud](#actividad-3-exploración-práctica-de-proveedores-cloud)
- [Actividad 4. Creación de un recurso en la nube](#actividad-4-creación-de-un-recurso-en-la-nube)
- [Actividad 5. Ensayo análisis de mercado](#actividad-5-ensayo-análisis-de-mercado)
- [Conclusiones](#conclusiones)
- [Referencias](#referencias)

## Actividad 1. Investigación y mapa conceptual de los modelos de servicio

Evidencia: fichas de investigación de los ocho modelos, mapa conceptual y tabla comparativa. Las definiciones de IaaS, PaaS y SaaS siguen el modelo del NIST (Mell & Grance, 2011) y se complementan con los modelos emergentes (FaaS, CaaS, DBaaS, AIaaS y XaaS) descritos en la guía de la práctica (Instituto Politécnico Nacional \[IPN\], 2025).

### 1.1 Fichas de investigación de los ocho modelos

Cada ficha indica la definición, lo que gestiona el usuario frente al proveedor, tres o más servicios reales de distintos proveedores, un caso de uso donde el modelo es la mejor opción y una limitación.

#### IaaS — Infraestructura como servicio

| Aspecto | Detalle |
|---|---|
| **Definición** | Modelo en el que el proveedor entrega cómputo, almacenamiento y red **virtualizados y bajo demanda**. El cliente los configura casi como si fueran su propio centro de datos, pero sin comprar ni mantener el hardware, y paga según el consumo. Es la capa de menor abstracción y mayor control (Mell & Grance, 2011). |
| **Tú gestionas** | Sistema operativo invitado y sus parches, middleware, runtime, aplicaciones, datos, reglas de red y firewall virtual, respaldos y dimensionamiento de las máquinas. |
| **Proveedor gestiona** | Centros de datos, energía y enfriamiento, servidores físicos, almacenamiento, red física y la capa de virtualización (hipervisor). |
| **Servicios reales** | • **AWS:** Amazon EC2<br>• **Microsoft Azure:** Azure Virtual Machines<br>• **Google Cloud:** Compute Engine<br>• **Oracle Cloud:** OCI Compute |
| **Mejor caso de uso** | Migrar sin rediseñar («lift and shift») una aplicación heredada que depende de un sistema operativo o configuración específicos, o levantar entornos de prueba temporales que se destruyen al terminar. |
| **Limitación** | La responsabilidad operativa y de seguridad del sistema operativo hacia arriba es del usuario, por lo que exige más administración y es fácil sobredimensionar los recursos y pagar de más. |

#### PaaS — Plataforma como servicio

| Aspecto | Detalle |
|---|---|
| **Definición** | Plataforma gestionada en la que el equipo de desarrollo **despliega su código** sin administrar servidores, sistema operativo ni runtime. El proveedor ofrece el entorno de ejecución, el balanceo de carga y el escalado. |
| **Tú gestionas** | El código de la aplicación, su configuración y los datos. |
| **Proveedor gestiona** | Infraestructura, sistema operativo, middleware, runtime, parches, balanceo de carga y escalado automático. |
| **Servicios reales** | • **AWS:** AWS Elastic Beanstalk<br>• **Microsoft Azure:** Azure App Service<br>• **Google Cloud:** App Engine<br>• **Independientes:** Render y Railway (alternativas modernas ante el declive de Heroku, según la guía de la práctica) |
| **Mejor caso de uso** | Un equipo pequeño que publica una API o una aplicación web (Django, Node.js, Spring) y necesita escalar sin contratar a un equipo de infraestructura. |
| **Limitación** | Menos control y personalización: se depende de los lenguajes, versiones y límites que soporte la plataforma, y migrar a otro proveedor puede exigir cambios en la aplicación (dependencia o «lock-in»). |

#### SaaS — Software como servicio

| Aspecto | Detalle |
|---|---|
| **Definición** | Aplicación **completa y lista para usar**, entregada por internet mediante suscripción y accesible desde el navegador o una app. El usuario no instala ni mantiene nada. |
| **Tú gestionas** | Usuarios y permisos, configuración funcional de la aplicación y los datos que captura. |
| **Proveedor gestiona** | Toda la pila: infraestructura, plataforma, aplicación, actualizaciones, disponibilidad y seguridad base. |
| **Servicios reales** | • **Microsoft:** Microsoft 365<br>• **Google:** Google Workspace<br>• **Salesforce:** Sales Cloud (CRM)<br>• **AWS:** Amazon Connect (centro de contacto)<br>• **Zoom:** Zoom Workplace |
| **Mejor caso de uso** | Una escuela o empresa que requiere correo, documentos colaborativos y videollamadas de inmediato, sin mantener servidores ni licencias locales. |
| **Limitación** | Personalización limitada y dependencia total del proveedor (precios, cambios de funciones, ubicación de los datos); exportar la información puede ser complicado. |

#### FaaS — Funciones como servicio (serverless)

| Aspecto | Detalle |
|---|---|
| **Definición** | Modelo **serverless** donde se sube únicamente el código de funciones que se ejecutan **al ocurrir un evento** (una petición HTTP, un archivo subido, un mensaje en una cola). Escala automáticamente, incluso hasta cero, y se cobra por ejecución. |
| **Tú gestionas** | El código de cada función, sus disparadores (triggers), permisos y los límites de memoria y tiempo. |
| **Proveedor gestiona** | Servidores, sistema operativo, runtime, escalado automático, alta disponibilidad y balanceo. |
| **Servicios reales** | • **AWS:** AWS Lambda<br>• **Microsoft Azure:** Azure Functions<br>• **Google Cloud:** Cloud Run functions (antes Cloud Functions)<br>• **Oracle Cloud:** OCI Functions |
| **Mejor caso de uso** | Procesar automáticamente una imagen cada vez que se sube a un bucket de almacenamiento, o exponer una API ligera con tráfico impredecible pagando solo por las invocaciones. |
| **Limitación** | Arranque en frío (latencia en la primera invocación), límites de duración (por ejemplo, 15 minutos en AWS Lambda), ejecución sin estado y mayor dificultad para depurar y monitorear sistemas con muchas funciones. |

#### CaaS — Contenedores como servicio

| Aspecto | Detalle |
|---|---|
| **Definición** | Servicio que ofrece una plataforma **administrada para ejecutar y orquestar contenedores**, normalmente con Kubernetes. Permite empaquetar la aplicación con sus dependencias y desplegarla igual en cualquier entorno. |
| **Tú gestionas** | Imágenes de contenedor, manifiestos y despliegues, configuración de la aplicación, datos y políticas de red; en algunos modos, también los nodos de trabajo. |
| **Proveedor gestiona** | El plano de control de Kubernetes, las actualizaciones del clúster, la infraestructura subyacente y, en los modos totalmente administrados, la gestión de los nodos. |
| **Servicios reales** | • **AWS:** Amazon EKS<br>• **Microsoft Azure:** Azure Kubernetes Service (AKS)<br>• **Google Cloud:** Google Kubernetes Engine (GKE)<br>• **Red Hat:** OpenShift |
| **Mejor caso de uso** | Arquitecturas de **microservicios** con despliegues frecuentes, o aplicaciones que deben ser portables entre nubes y entornos locales. |
| **Limitación** | Curva de aprendizaje alta y complejidad operativa de Kubernetes; el clúster genera costos aun sin tráfico y exige buenas prácticas de seguridad y observabilidad. |

#### DBaaS — Base de datos como servicio

| Aspecto | Detalle |
|---|---|
| **Definición** | Base de datos **gestionada**: el proveedor aprovisiona el motor, lo instala, lo parcha, hace los respaldos, configura réplicas y garantiza la disponibilidad; el usuario solo se conecta y la utiliza. |
| **Tú gestionas** | Diseño del esquema, consultas, índices, usuarios y permisos de acceso, y los datos. |
| **Proveedor gestiona** | Hardware, instalación y parches del motor, respaldos automáticos, replicación, alta disponibilidad y escalado. |
| **Servicios reales** | • **AWS:** Amazon RDS y Amazon Aurora<br>• **Microsoft Azure:** Azure SQL Database y Azure Cosmos DB<br>• **Google Cloud:** Cloud SQL y Cloud Spanner<br>• **MongoDB:** MongoDB Atlas (multinube) |
| **Mejor caso de uso** | Una aplicación web que requiere una base de datos relacional con respaldos y alta disponibilidad, sin contar con un administrador de bases de datos (DBA) dedicado. |
| **Limitación** | El costo crece con el almacenamiento, las operaciones y las réplicas; hay menos acceso a la configuración fina del motor, y salir del proveedor (migración y costos de transferencia) puede ser complicado. |

#### AIaaS — Inteligencia artificial como servicio

| Aspecto | Detalle |
|---|---|
| **Definición** | Capacidades de inteligencia artificial (modelos de lenguaje, visión, voz, traducción) ofrecidas **vía API o plataformas gestionadas**, de modo que no es necesario entrenar ni alojar modelos propios. |
| **Tú gestionas** | Los datos, las instrucciones (prompts), la integración mediante API, la evaluación de resultados, los controles de seguridad (guardrails) y, opcionalmente, el ajuste fino del modelo. |
| **Proveedor gestiona** | Los modelos, los aceleradores (GPU/TPU), el entrenamiento, el escalado y la infraestructura de inferencia. |
| **Servicios reales** | • **AWS:** Amazon Bedrock<br>• **Microsoft Azure:** Azure OpenAI Service<br>• **Google Cloud:** Vertex AI<br>• **Oracle Cloud:** OCI Generative AI |
| **Mejor caso de uso** | Un chatbot de atención al cliente o un resumidor de documentos que se integra por API en pocos días, sin comprar infraestructura de GPU ni contratar a un equipo de investigación. |
| **Limitación** | Costos por uso (tokens) difíciles de predecir, riesgo de fuga o uso indebido de datos sensibles, posibilidad de respuestas incorrectas («alucinaciones») y dependencia de las versiones y políticas del proveedor del modelo. |

#### XaaS — Todo como servicio

| Aspecto | Detalle |
|---|---|
| **Definición** | Término **paraguas** para cualquier recurso de TI ofrecido como servicio, por suscripción o consumo. Además de IaaS, PaaS y SaaS incluye recuperación ante desastres (DRaaS), redes (NaaS), seguridad (SECaaS), comunicaciones unificadas (UCaaS) y hardware (HaaS), entre otros. |
| **Tú gestionas** | Depende del servicio contratado; normalmente defines políticas, configuración y uso, y consumes el resultado. |
| **Proveedor gestiona** | La operación, el mantenimiento, la actualización y la disponibilidad del recurso ofrecido. |
| **Servicios reales** | • **CrowdStrike:** Falcon (SECaaS)<br>• **Zscaler:** Zscaler Zero Trust Exchange (seguridad de red y acceso, SECaaS)<br>• **Dell:** APEX (HaaS)<br>• **AWS:** AWS Elastic Disaster Recovery (DRaaS) |
| **Mejor caso de uso** | Una empresa mediana sin equipo de ciberseguridad 24/7 que contrata detección y respuesta gestionadas (SECaaS) en lugar de operar su propio centro de operaciones de seguridad. |
| **Limitación** | Fragmentación de proveedores y contratos, dificultad para integrar y controlar costos («service sprawl») y dependencia de terceros en funciones críticas. |

### 1.2 Mapa conceptual de los modelos de servicio

![Mapa conceptual de los ocho modelos de servicio: progresión de abstracción IaaS, CaaS, PaaS, FaaS y SaaS, con DBaaS y AIaaS como servicios especializados, todos dentro del concepto paraguas XaaS.](../../evidencias/P03/A1-mapa-conceptual.png)

***Figura 1.** Mapa conceptual de los ocho modelos de servicio en la nube (elaboración propia).*

#### ¿Cuál es la progresión de abstracción desde IaaS hasta SaaS?

El NIST define tres capas de servicio (Mell & Grance, 2011). En **IaaS** el proveedor entrega recursos virtualizados y el usuario administra desde el sistema operativo hacia arriba. En **PaaS** el proveedor asume también el sistema operativo, el middleware y el runtime, y el usuario solo entrega código y datos. En **SaaS** el proveedor entrega la aplicación completa y el usuario solo la configura y la usa. En cada escalón el proveedor absorbe una capa más de la pila: el usuario cede control y personalización a cambio de menos trabajo operativo, mayor rapidez de adopción y costos más predecibles.

#### ¿Dónde se ubican FaaS, CaaS, DBaaS y AIaaS en esa escala?

**CaaS** queda entre IaaS y PaaS: el proveedor administra la plataforma de orquestación (Kubernetes), pero el usuario sigue empaquetando y operando sus contenedores. **FaaS** queda entre PaaS y SaaS: el usuario aporta solo el código de cada función y el proveedor gestiona todo lo demás, incluido el escalado, aunque todavía hay que programar la aplicación. **DBaaS** y **AIaaS** no son un peldaño más de la escalera, sino servicios especializados que se montan sobre la capa de plataforma: DBaaS entrega la capa de datos ya administrada, y AIaaS entrega modelos de inteligencia artificial por API; este último se acerca a SaaS cuando se consume ya integrado en una aplicación, como un asistente. Ambos se relacionan, por ejemplo, a través de las bases de datos vectoriales que usan las aplicaciones de IA.

#### ¿Cómo se relaciona XaaS con todos los demás?

**XaaS** es el concepto paraguas: todos los modelos anteriores son casos particulares de ofrecer un recurso de TI «como servicio». Además, XaaS abarca ofertas que no encajan en la escalera clásica, como recuperación ante desastres (DRaaS), redes (NaaS), seguridad (SECaaS), comunicaciones unificadas (UCaaS) y hardware (HaaS). Por eso en el mapa aparece como un recuadro que envuelve a los demás modelos.

### 1.3 Tabla comparativa de los modelos de servicio

***Tabla 1.** Comparación de los modelos de servicio con ejemplos en AWS, Azure y Google Cloud.*

| **Modelo** | **Tú gestionas**                                     | **Proveedor gestiona**                                                             | **Ejemplo AWS**                   | **Ejemplo Azure**              | **Ejemplo GCP**                             |
|------------|------------------------------------------------------|------------------------------------------------------------------------------------|-----------------------------------|--------------------------------|---------------------------------------------|
| **IaaS**   | SO, parches, middleware, runtime, apps y datos       | Hardware, red, almacenamiento y virtualización                                     | Amazon EC2                        | Azure Virtual Machines         | Compute Engine                              |
| **PaaS**   | Código de la app, configuración y datos              | Infraestructura, SO, runtime, escalado y parches                                   | AWS Elastic Beanstalk             | Azure App Service              | App Engine                                  |
| **SaaS**   | Usuarios, permisos, configuración y datos capturados | Toda la pila y la aplicación                                                       | Amazon Connect, Amazon QuickSight | Microsoft 365, Dynamics 365    | Google Workspace                            |
| **FaaS**   | Código de cada función y sus triggers                | Servidores, SO, runtime y escalado automático                                      | AWS Lambda                        | Azure Functions                | Cloud Run functions (antes Cloud Functions) |
| **CaaS**   | Imágenes de contenedor, manifiestos, apps y datos    | Plano de control de Kubernetes e infraestructura (y nodos, en modos administrados) | Amazon EKS                        | Azure AKS                      | Google GKE                                  |
| **DBaaS**  | Esquema, consultas, usuarios y datos                 | Motor, parches, respaldos, réplicas y disponibilidad                               | Amazon RDS / Aurora               | Azure SQL Database / Cosmos DB | Cloud SQL / Cloud Spanner                   |
| **AIaaS**  | Datos, prompts, integración por API y guardrails     | Modelos, GPU/TPU, entrenamiento e inferencia                                       | Amazon Bedrock                    | Azure OpenAI Service           | Vertex AI                                   |

*Nota.* Los servicios corresponden a la documentación oficial de cada proveedor (Amazon Web Services, s. f.; Google Cloud, s. f.; Microsoft, s. f.). XaaS no se incluye en la tabla porque es un concepto paraguas, no un servicio concreto.

## Actividad 2. Análisis comparativo de modelos de despliegue

Evidencia: fichas de los ocho modelos de despliegue y respuestas escritas a las cuatro preguntas de análisis. Los datos de adopción y de mercado provienen de la guía de la práctica (IPN, 2025); los ejemplos de implementación se sustentan en las fuentes citadas.

### 2.1 Fichas de los modelos de despliegue

#### Nube pública

| Aspecto | Detalle |
|---|---|
| **Definición** | Infraestructura que pertenece a un proveedor y que este comparte entre muchos clientes (multiinquilino). Se contrata por internet, se paga según el uso y el proveedor se encarga del hardware y de los centros de datos. |
| **Ventajas** | • Sin inversión inicial: se pasa de gasto de capital a gasto operativo.<br>• Escalabilidad casi inmediata y catálogo muy amplio de servicios (IA, analítica, bases de datos).<br>• Alta disponibilidad mediante múltiples regiones y zonas del proveedor. |
| **Desventajas** | • Menor control sobre la ubicación física y la configuración de la infraestructura.<br>• Riesgo de dependencia del proveedor (lock-in) y de costos que crecen sin una gestión financiera (FinOps).<br>• El cumplimiento y la residencia de los datos deben verificarse caso por caso. |
| **Quién se beneficia más** | Startups, pymes, equipos de desarrollo, comercio electrónico y cualquier organización con demanda variable. La guía de la práctica reporta que el 97% de las empresas usa al menos una nube pública (IPN, 2025). |
| **Ejemplo real** | Netflix completó en 2016 la migración de sus sistemas a AWS y hoy opera allí sus servicios de cara al cliente; la entrega del video usa su propia red de contenidos, Open Connect (Netflix, 2016). |

#### Nube privada

| Aspecto | Detalle |
|---|---|
| **Definición** | Infraestructura de nube dedicada a una sola organización, ya sea en sus propias instalaciones o alojada por un tercero. Ofrece virtualización y autoservicio como la nube pública, pero con acceso exclusivo. |
| **Ventajas** | • Control total sobre los datos, la seguridad y el cumplimiento normativo.<br>• Rendimiento predecible y posibilidad de personalizar hardware y redes.<br>• Adecuada para cargas estables y de largo plazo. |
| **Desventajas** | • Inversión inicial y costos de operación elevados.<br>• La capacidad se limita a lo que la organización posee; el escalado es más lento.<br>• Requiere personal especializado y ofrece un catálogo de servicios más reducido. |
| **Quién se beneficia más** | Gobierno, bancos, defensa e instituciones de investigación con datos muy regulados o cargas estables. La guía señala un renacimiento de OpenStack por los cambios de licenciamiento de VMware/Broadcom (IPN, 2025). |
| **Ejemplo real** | El CERN opera una nube privada basada en OpenStack que proporciona cómputo a sus experimentos de física (CERN, s. f.). |

#### Nube híbrida

| Aspecto | Detalle |
|---|---|
| **Definición** | Combinación de una nube privada o centro de datos propio con una nube pública, conectadas y gestionadas de forma coordinada para poder ubicar cada carga de trabajo donde convenga. |
| **Ventajas** | • Mantiene datos sensibles o sistemas heredados en un entorno controlado y usa la nube pública para picos de demanda, analítica o recuperación ante desastres.<br>• Permite migrar de forma gradual y no de golpe.<br>• Reduce el riesgo de depender de un único entorno. |
| **Desventajas** | • Complejidad de integración, redes y seguridad entre dos entornos distintos.<br>• Costos de conectividad dedicada y de transferencia de datos.<br>• Necesita herramientas de gestión unificada (AWS Outposts, Azure Arc, Google Anthos) y personal calificado. |
| **Quién se beneficia más** | Hospitales, bancos y aseguradoras, manufactura y gobierno: organizaciones con sistemas heredados o datos regulados que además buscan agilidad. Según la guía, hoy el 73% adopta este modelo y Gartner proyecta 90% para 2027 (IPN, 2025). |
| **Ejemplo real** | En 2021 Nasdaq y AWS anunciaron la migración de los mercados de Norteamérica; AWS Outposts se integra en el centro de datos principal de Nasdaq (Carteret, Nueva Jersey) para conservar baja latencia con sus sistemas locales y aprovechar servicios en la nube (Amazon, 2021). |

#### Multi-cloud

| Aspecto | Detalle |
|---|---|
| **Definición** | Uso simultáneo de dos o más proveedores de nube pública (por ejemplo, AWS y Azure) para distintas cargas de trabajo o como respaldo mutuo, sin depender de uno solo. |
| **Ventajas** | • Evita el vendor lock-in y mejora el poder de negociación.<br>• Permite elegir el mejor servicio de cada proveedor (por ejemplo, IA en uno y bases de datos en otro).<br>• Mayor resiliencia ante la falla de un proveedor o de una región, y flexibilidad para cumplir con residencia de datos. |
| **Desventajas** | • Complejidad operativa: cada nube tiene consolas, redes, gestión de identidad (IAM) y facturaciones distintas.<br>• Costos de transferencia de datos entre nubes y riesgo de políticas de seguridad inconsistentes.<br>• Exige habilidades diversas y herramientas de abstracción como Terraform, OpenTofu, Pulumi o Crossplane. |
| **Quién se beneficia más** | Grandes empresas y plataformas globales con equipos de ingeniería maduros o con requisitos estrictos de resiliencia y cumplimiento. La guía cita una adopción de 89–93% (IPN, 2025). |
| **Ejemplo real** | Uber anunció en 2023 acuerdos con Oracle y Google Cloud para cerrar sus centros de datos propios y mover cargas a ambas nubes, además de utilizar AWS (Global Finance, 2023). |

#### Nube distribuida

| Aspecto | Detalle |
|---|---|
| **Definición** | Servicios de nube pública que se ejecutan en múltiples ubicaciones físicas (centros de datos del cliente, ciudades o sedes de socios), pero que el proveedor opera, actualiza y gestiona de forma centralizada. |
| **Ventajas** | • Acerca los servicios de la nube a donde se necesitan, con menor latencia.<br>• Ayuda a cumplir requisitos de residencia de datos sin renunciar a las API y la experiencia de la nube.<br>• Operación y actualizaciones centralizadas. |
| **Desventajas** | • Catálogo de servicios más limitado que el de una región completa.<br>• Costos más altos y, en ocasiones, hardware dedicado propiedad del proveedor.<br>• Fuerte dependencia del proveedor y de su modelo de gestión. |
| **Quién se beneficia más** | Empresas con cargas sensibles a la latencia (medios, finanzas) o sujetas a regulación que exige datos locales, y entidades de gobierno. Oracle y Microsoft aparecen como líderes en el cuadrante de Gartner 2025 (IPN, 2025). |
| **Ejemplo real** | AWS Local Zones: la primera se abrió en Los Ángeles en 2019 como extensión de una región de AWS, cerca de usuarios que requieren latencia muy baja, como la producción de video (Amazon, 2019). |

#### Edge computing (borde)

| Aspecto | Detalle |
|---|---|
| **Definición** | Procesamiento de datos cerca de donde se generan (sensores, dispositivos, antenas, tiendas, fábricas) en lugar de enviarlos siempre a un centro de datos lejano; a la nube central solo se manda lo necesario. |
| **Ventajas** | • Latencia muy baja y respuesta en tiempo casi real.<br>• Ahorro de ancho de banda y de costos de transferencia.<br>• Puede operar con conectividad limitada o intermitente, y los datos sensibles permanecen locales. |
| **Desventajas** | • Gestionar muchos dispositivos y sitios distribuidos es complejo.<br>• Recursos de cómputo limitados y mayor exposición física a ataques o robo.<br>• Dificultad para actualizar, monitorear y estandarizar a gran escala. |
| **Quién se beneficia más** | Manufactura, minería, transporte y logística, salud, telecomunicaciones y comercio con cargas de tiempo real o mala conectividad. La guía estima el mercado en $156.2B USD (2024) y $1.12T USD (2032) (IPN, 2025). |
| **Ejemplo real** | Verizon 5G Edge con AWS Wavelength coloca cómputo dentro de la red 5G del operador para aplicaciones de latencia ultrabaja, como analítica de video o realidad aumentada (Verizon, s. f.). |

#### Nube soberana

| Aspecto | Detalle |
|---|---|
| **Definición** | Nube cuyos datos y operación quedan confinados dentro de una jurisdicción nacional o regional: los datos residen en el territorio, la operan personas y una entidad legal locales y se busca que queden fuera del alcance de leyes extranjeras. |
| **Ventajas** | • Mayor control legal y regulatorio sobre los datos.<br>• Facilita cumplir con normas de residencia y confidencialidad (gobierno, defensa, salud, finanzas).<br>• Aumenta la confianza de clientes y ciudadanos. |
| **Desventajas** | • Costos más altos y catálogo de servicios más reducido.<br>• Menor escala e innovación que las regiones globales de los grandes proveedores.<br>• No existe una definición única de «soberanía»: en la práctica puede ser solo parcial. |
| **Quién se beneficia más** | Gobiernos, defensa, infraestructura crítica y sectores muy regulados de la Unión Europea u otras regiones con exigencias de soberanía. La guía proyecta un mercado de $154B USD (2025) a $823B USD (2032) (IPN, 2025). |
| **Ejemplo real** | AWS European Sovereign Cloud, lanzada en enero de 2026 con infraestructura en la Unión Europea (Alemania), para clientes que requieren residencia y operación europeas (Amazon, 2026). Otro ejemplo es Bleu en Francia (IPN, 2025). |

#### Nube comunitaria

| Aspecto | Detalle |
|---|---|
| **Definición** | Infraestructura compartida por un grupo de organizaciones con intereses, requisitos de seguridad o cumplimiento en común (por ejemplo, agencias de gobierno o universidades). Puede ser administrada por ellas mismas o por un tercero (Mell & Grance, 2011). |
| **Ventajas** | • Reparte los costos entre los miembros.<br>• Cumple requisitos regulatorios o de misión compartidos.<br>• Ofrece más control que una nube pública y favorece la colaboración. |
| **Desventajas** | • Gobernanza compleja: hay que acordar reglas entre varios miembros.<br>• Escala y recursos más limitados que los de una nube pública.<br>• Según la guía, el modelo está siendo absorbido por la nube soberana y las nubes industriales (IPN, 2025). |
| **Quién se beneficia más** | Consorcios universitarios y de investigación (cómputo de alto rendimiento), agencias de gobierno y sectores como salud o finanzas que comparten regulaciones. |
| **Ejemplo real** | AWS GovCloud (US): regiones aisladas para agencias del gobierno de EE. UU. y sus contratistas, diseñadas para regímenes de cumplimiento propios de esa comunidad, como FedRAMP e ITAR (IPN, 2025). |

### 2.2 Preguntas de análisis

#### a) ¿Por qué una empresa mexicana del sector salud podría preferir una nube híbrida en lugar de una nube pública?

Una institución de salud en México maneja **datos personales sensibles** (diagnósticos, expedientes clínicos, estudios de imagen). La Ley Federal de Protección de Datos Personales en Posesión de los Particulares (LFPDPPP), cuya versión vigente se publicó en el Diario Oficial de la Federación el 20 de marzo de 2025, exige para este tipo de datos consentimiento, medidas de seguridad y control de las transferencias (Cámara de Diputados, 2025). A ello se suman normas del sector como la NOM-004-SSA3-2012, del expediente clínico, y la NOM-024-SSA3-2012, de los sistemas de información de registro electrónico para la salud. Una nube híbrida permite conservar en un entorno controlado (centro de datos propio o nube privada) los sistemas y datos más sensibles y decidir con precisión qué se envía a la nube pública, lo que simplifica las auditorías y reduce el riesgo regulatorio.

También hay razones técnicas y operativas. Muchos hospitales dependen de sistemas heredados (sistemas de información hospitalaria, archivos de imágenes DICOM, equipos médicos conectados) que no se migran fácilmente y que deben seguir funcionando con baja latencia, aunque falle la conexión a internet. Al mismo tiempo, la nube pública ofrece elasticidad y servicios que un hospital difícilmente construiría por su cuenta: analítica, apoyo diagnóstico con IA, telemedicina, respaldo y recuperación ante desastres. La nube híbrida combina ambas cosas y permite una migración gradual; coincide con la tendencia que reporta la guía de la práctica, donde el 73% de las organizaciones ya usa este modelo y Gartner proyecta 90% para 2027 (IPN, 2025). Una nube pública no está prohibida para salud, pero exigiría un análisis de riesgos, contratos y controles de cifrado más estrictos.

#### b) ¿Qué ventaja tiene el modelo multi-cloud sobre depender de un solo proveedor? ¿Cuál es su principal desafío?

La principal ventaja es **reducir la dependencia de un único proveedor** (vendor lock-in). Con varios proveedores, una organización conserva poder de negociación sobre precios, puede elegir el mejor servicio de cada nube (por ejemplo, inteligencia artificial en una y bases de datos en otra) y gana resiliencia: si falla un proveedor o una región completa, las cargas críticas pueden seguir operando en otro. También permite cumplir requisitos de residencia de datos al ubicar cada carga en la región o el proveedor adecuados. La guía de la práctica reporta que entre 89% y 93% de las empresas ya usa más de un proveedor (IPN, 2025), lo que muestra que se trata de una práctica común y no de una excepción.

El principal desafío es la **complejidad operativa y de gobierno**. Cada nube tiene consolas, redes, modelos de identidad (IAM), servicios y facturación distintos, por lo que el equipo necesita habilidades en varias plataformas, y es más fácil dejar brechas de seguridad por políticas inconsistentes. Además, mover datos entre nubes genera costos de transferencia y latencia. Para mitigarlo se recurre a herramientas de infraestructura como código y abstracción (Terraform, OpenTofu, Pulumi, Crossplane), a Kubernetes como capa portable y a prácticas de gestión financiera (FinOps). En consecuencia, multi-cloud conviene cuando los beneficios en resiliencia o cumplimiento justifican ese costo adicional de operación.

#### c) Con la apertura de regiones de AWS, Azure, GCP y Alibaba en Querétaro, ¿qué implicaciones tiene para la soberanía de datos en México? ¿Será suficiente para cumplir con la Ley Federal de Protección de Datos Personales?

Según la guía de la práctica, Azure abrió su región en México en mayo de 2024, Google Cloud en diciembre de 2024, AWS en enero de 2025 y Alibaba Cloud en febrero de 2025 (IPN, 2025). Esto permite que los datos residan físicamente en territorio mexicano, reduce la latencia y facilita contratos con gobierno y sectores regulados que piden residencia local; además, disminuye la necesidad de transferencias internacionales. Sin embargo, **residencia de datos no es lo mismo que soberanía**. Los proveedores son empresas extranjeras sujetas a las leyes de sus países de origen (por ejemplo, la ley CLOUD Act en Estados Unidos permite requerir datos a proveedores estadounidenses, aunque estén almacenados fuera); además, importan quién controla las llaves de cifrado, dónde viajan los metadatos, la telemetría y el soporte remoto, y si todos los servicios y respaldos permanecen en la región. Por eso estas regiones son un paso hacia la soberanía, pero no equivalen a una nube soberana en el sentido descrito en la ficha correspondiente.

Respecto a la ley, la LFPDPPP publicada el 20 de marzo de 2025 entró en vigor el 21 de marzo de 2025, sustituyó a la de 2010 y trasladó las funciones del extinto INAI a la Secretaría Anticorrupción y Buen Gobierno (EY México, 2025; Hogan Lovells, 2025). Hasta donde muestran las fuentes consultadas, la ley no establece de forma general que los datos deban almacenarse dentro del país; en cambio, impone obligaciones al **responsable**: respetar los principios de protección de datos, contar con aviso de privacidad y consentimiento, aplicar medidas de seguridad, formalizar la relación con la **persona encargada** (el proveedor de nube suele actuar con ese carácter) y cumplir las reglas de transferencias, cuyo artículo 36 enumera los casos que no requieren consentimiento, como cuando la transferencia está prevista en una ley o tratado (Cámara de Diputados, 2025). Por lo tanto, tener una región en Querétaro **ayuda, pero no es suficiente**: el cumplimiento depende de cómo la organización contrate, configure y gobierne el servicio, y puede haber requisitos sectoriales adicionales (por ejemplo, en salud o en el sector financiero).

#### d) ¿En qué escenarios el edge computing ofrece ventajas sobre el cloud centralizado? Menciona al menos dos industrias específicas.

El edge computing resulta superior cuando el tiempo de respuesta es crítico (decisiones en milisegundos), cuando se generan volúmenes de datos tan grandes que enviarlos todos a la nube sería lento o costoso, cuando la conectividad es limitada o intermitente y cuando los datos sensibles conviene mantenerlos en el sitio donde se producen. En esos casos, procesar localmente y enviar a la nube central solo resultados o datos agregados reduce latencia, consumo de ancho de banda y riesgo de exposición. La guía de la práctica estima que este mercado pasará de \$156.2B USD en 2024 a \$1.12T USD en 2032 (IPN, 2025).

En la **manufactura**, por ejemplo, en las plantas automotrices del Bajío, la visión por computadora en la línea de producción debe detectar defectos y detener una máquina en tiempo real; esperar el viaje de ida y vuelta a una región en la nube sería inviable. La misma lógica aplica al mantenimiento predictivo con sensores. En la **minería**, relevante para Zacatecas, las minas y los sitios remotos tienen conectividad limitada, por lo que el monitoreo de maquinaria, ventilación y seguridad de los trabajadores debe funcionar localmente aun sin enlace estable. Otros casos son la **salud** (monitoreo de pacientes y equipos de quirófano) y el transporte autónomo. El edge no sustituye a la nube centralizada: lo habitual es entrenar los modelos y hacer analítica histórica en la nube y ejecutar la inferencia en el borde.

## Actividad 3. Exploración práctica de proveedores cloud

Capturas de las consolas de Microsoft Azure y AWS, con la disponibilidad de capa gratuita y un caso de uso por servicio.

### Azure

![Página de inicio del portal de Azure con los servicios y recursos recientes](../../evidencias/P03/1_1.png)

#### Máquinas virtuales (IaaS)

![Azure: Máquinas virtuales](../../evidencias/P03/1_2.png)

Si tiene capa gratutita, serviría para levantar un servidor en Linux para alojar el backend.

#### App Service (PaaS)

![Azure: App Services](../../evidencias/P03/1_3.png)

Si tiene plan gratuito, Subir una página web en Python o Node.js para que se publique automáticamente sin tener que configurar el sistema operativo Linux.

#### Kubernetes (CaaS)

![Azure: Centro de Kubernetes](../../evidencias/P03/1_4.png)

No es totalmente gratuito solo unas cuantas Orquestar una aplicación grande de comercio electrónico dividida en varios contenedores Docker para que soporte miles de visitas.

#### SQL Database (DBaaS)

![Azure: SQL databases](../../evidencias/P03/1_5.png)

Si también tiene su plan gratuito, Guardar de forma segura las tablas de usuarios, contraseñas e inventario de una aplicación móvil con respaldos automáticos.

### AWS

![Página de inicio de la consola de AWS](../../evidencias/P03/1.png)

#### Amazon EC2 (IaaS)

![AWS: panel de EC2](../../evidencias/P03/2.png)

Si tiene, Levantar un servidor Linux desde cero para alojar el backend de un sistema escolar o configurar redes personalizadas.

#### AWS Elastic Beanstalk (PaaS)

![AWS: Elastic Beanstalk](../../evidencias/P03/3.png)

Subir una página web en Python o Node.js para que se publique automáticamente sin tener que configurar el sistema operativo Linux.

#### AWS Lambda (FaaS)

![AWS: Lambda](../../evidencias/P03/4.png)

Si tiene 1 millon de ejecuciones gratis al mes, Ejecutar una función pequeña que envíe un correo de confirmación o genere un PDF justo cuando un usuario se registra.

#### Amazon EKS (CaaS)

![AWS: Elastic Kubernetes Service](../../evidencias/P03/5.png)

Parcial solo la administración es gratuita, Orquestar una aplicación grande de comercio electrónico dividida en varios contenedores Docker para que soporte miles de visitas.

#### Amazon RDS y Aurora (DBaaS)

![AWS: Aurora y RDS](../../evidencias/P03/6.png)

Guardar de forma segura las tablas de usuarios, contraseñas e inventario de una aplicación móvil con respaldos automáticos.

#### Amazon Bedrock (AIaaS)

![AWS: Amazon Bedrock](../../evidencias/P03/7.png)

Integrar un asistente virtual (chatbot) que responda dudas de clientes o analice documentos automáticamente dentro de una app.

## Actividad 4. Creación de un recurso en la nube

Se creó una función **serverless** en AWS Lambda (`Practica3-SistemasDistribuidos`, Python 3.12), se expuso mediante un trigger HTTP en API Gateway, se probó el endpoint y, al terminar, se eliminó la función para no generar costos.

**1. Creación de la función.**

![Lambda: Crear función desde cero](../../evidencias/P03/A4-1.png)

**2. Función creada correctamente.**

![Lambda: función creada](../../evidencias/P03/A4-2.png)

**3. Código de la función actualizado.**

![Lambda: editor de código con lambda_function.py](../../evidencias/P03/A4-3.png)

**4. Trigger de API Gateway configurado.**

![Lambda: desencadenador de API Gateway con su punto de enlace](../../evidencias/P03/A4-4.png)

**5. Prueba del endpoint desde el navegador (respuesta JSON).**

![Respuesta JSON de la función al abrir el endpoint en el navegador](../../evidencias/P03/A4-5.png)

**6. Eliminación de la función al finalizar.**

![Lambda: función eliminada, lista de funciones vacía](../../evidencias/P03/A4-6.png)

## Actividad 5. Ensayo análisis de mercado

***Transformación del mercado cloud en 2025: Inteligencia Artificial, Neoclouds y el auge de México***

El ecosistema global del cómputo en la nube ha alcanzado una madurez sin precedentes, superando los 330,000 millones de dólares en ingresos anuales. Actualmente, el mercado de infraestructura y plataforma sigue liderado por tres grandes hiperescaladores que concentran cerca del 67% de la participación mundial: Amazon Web Services (AWS) se mantiene en primer lugar con aproximadamente el 30-31% del mercado, seguido muy de cerca por Microsoft Azure con un 24-25%, y Google Cloud Platform (GCP) en tercera posición con un 11-12%. Sin embargo, el panorama competitivo ya no es exclusivo de este trío. Proveedores tradicionales como Oracle Cloud Infrastructure (OCI) han experimentado un repunte notable gracias a sus alianzas multi-cloud y su liderazgo en nubes distribuidas y bases de datos autónomas. Paralelamente, han irrumpido los llamados *neoclouds*, como CoreWeave o Lambda Labs, que son proveedores especializados exclusivamente en rentar clústeres masivos de tarjetas gráficas (GPUs) de alto rendimiento con menor latencia y costos más competitivos que las nubes generalistas.

El motor principal detrás de esta reconfiguración es el crecimiento explosivo de la inteligencia artificial generativa (GenAI). El modelo de Inteligencia Artificial como Servicio (AIaaS), con tasas de crecimiento anual de entre el 40% y el 48%, ha transformado la nube de ser un simple almacén de servidores virtuales a convertirse en la fábrica de cómputo donde se entrenan y despliegan modelos de lenguaje a gran escala. Esta demanda explica por qué gigantes tecnológicos como Microsoft han comprometido inversiones históricas de hasta 80,000 millones de dólares en un solo año fiscal para construir centros de datos especializados en IA: quien controle la capacidad energética, el enfriamiento líquido y la infraestructura de GPUs dominará la próxima década del software empresarial.

En este contexto global, México se ha consolidado en 2025 como el epicentro del *cloud computing* en Latinoamérica, concentrado estratégicamente en el estado de Querétaro. La apertura de regiones locales de Microsoft Azure (mayo de 2024), Google Cloud (diciembre de 2024), AWS con una inversión histórica de 5,000 millones de dólares (enero de 2025) y Alibaba Cloud (febrero de 2025) impulsa una industria que, según la Asociación Mexicana de Data Centers (MEXDC), aportará el 5.2% del PIB nacional para 2029. Para los futuros egresados de Ingeniería en Sistemas Computacionales (ISC) del IPN, esta infraestructura local abre vacantes de alto valor en arquitectura de soluciones, ciberseguridad, ingeniería de datos y cumplimiento de soberanía de datos sin necesidad de emigrar. Para aprovechar esta ola durante la carrera, resulta indispensable desarrollar competencias prácticas en orquestación de contenedores con Kubernetes (CaaS), Infraestructura como Código (Terraform), arquitecturas *serverless* (FaaS), integración de APIs de IA generativa y certificaciones oficiales en al menos dos proveedores cloud.

## Conclusiones

### Jesús Alberto Centeno Soto

A través del desarrollo de esta práctica fue posible comprender que el cómputo en la nube actual va mucho más allá de los tres modelos clásicos del NIST (IaaS, PaaS y SaaS), integrando capas especializadas como FaaS, CaaS, DBaaS y AIaaS que reducen drásticamente la carga operativa del desarrollador. La exploración directa de las consolas de Microsoft Azure y AWS permitió identificar cómo cada proveedor estructura sus servicios reales y cómo la apertura de centros de datos en Querétaro acerca estas tecnologías al mercado nacional con menor latencia y mayor soberanía de datos. Finalmente, el despliegue práctico de una función serverless en AWS Lambda conectada mediante un trigger HTTP en API Gateway demostró la agilidad del modelo FaaS para publicar servicios funcionales en minutos sin administrar servidores dedicados, así como la importancia de eliminar los recursos al finalizar las pruebas para mantener una gestión responsable de costos en la nube.

### Erik Vladimir Solís Alcántara

El análisis realizado a lo largo de esta práctica permitió identificar con claridad la progresión de abstracción entre los distintos modelos de servicio en la nube, desde el control total de la infraestructura en IaaS hasta la especialización de capas como CaaS, DBaaS, AIaaS y FaaS. Asimismo, el estudio comparativo de los modelos de despliegue evidenció por qué arquitecturas como la nube híbrida, el enfoque multi-cloud y el edge computing son determinantes para cumplir con requisitos de latencia, continuidad operativa y regulación en México bajo la LFPDPPP. Por último, la revisión directa de Microsoft Azure y AWS junto con la implementación de una función en AWS Lambda expuesta mediante API Gateway comprobó la eficiencia del desarrollo serverless y la necesidad de depurar los recursos creados para evitar cargos innecesarios.

### Roberto de Asís Pérez Ángeles

Con la elaboración de esta práctica se logró consolidar una visión integral del ecosistema cloud actual, reconociendo cómo la adopción de modelos especializados y el impulso de la inteligencia artificial han transformado la forma en que se diseñan y escalan los sistemas distribuidos. Contrastar en la práctica las consolas y capas gratuitas de Azure y AWS, además de evaluar el impacto estratégico de las nuevas regiones instaladas en Querétaro, dejó ver el alcance real que estas plataformas tienen en la industria nacional. Finalmente, construir, probar y publicar un endpoint funcional con AWS Lambda y API Gateway reafirmó el potencial del paradigma FaaS para desplegar soluciones rápidas sin gestionar servidores físicos, manteniendo buenas prácticas de administración y control de costos al eliminar los servicios al concluir la prueba.

## Referencias

Amazon. (2019, diciembre). *AWS announces first AWS Local Zone in Los Angeles* \[Comunicado de prensa\]. <https://press.aboutamazon.com/2019/12/aws-announces-first-aws-local-zone-in-los-angeles>

Amazon. (2021, 30 de noviembre). *Nasdaq and AWS partner to transform capital markets* \[Comunicado de prensa\]. https://press.aboutamazon.com/2021/11/nasdaq-and-aws-partner-to-transform-capital-markets

Amazon. (2026, enero). *AWS launches AWS European Sovereign Cloud and announces expansion across Europe* \[Comunicado de prensa\]. https://press.aboutamazon.com/2026/1/aws-launches-aws-european-sovereign-cloud-and-announces-expansion-across-europe

Amazon Web Services. (s. f.). *Documentación de AWS*. https://docs.aws.amazon.com/

Cámara de Diputados del H. Congreso de la Unión. (2025, 20 de marzo). *Ley Federal de Protección de Datos Personales en Posesión de los Particulares*. Diario Oficial de la Federación. https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPDPPP.pdf

CERN. (s. f.). *CERN OpenStack private cloud guide*. https://clouddocs.web.cern.ch

EY México. (2025, 26 de marzo). *Law Flash: Entrada en vigor de la nueva Ley Federal de Protección de Datos Personales en Posesión de los Particulares*. https://www.ey.com/content/dam/ey-unified-site/ey-com/es-mx/technical/tax/documents/ey-law-flash-nueva-lfpdppp.pdf

Global Finance. (2023, marzo). *Uber adopts a multi-cloud approach*. https://www.gfmag.com/magazine/march-2023/uber-aws-oracle-google-cloud

Google Cloud. (s. f.). *Documentación de Google Cloud*. https://cloud.google.com/docs

Hogan Lovells. (2025). *Mexico’s new federal data protection law: What it means for companies*. https://www.hoganlovells.com/es/publications/mexicos-new-federal-data-protection-law-what-it-means-for-companies

Instituto Politécnico Nacional. (2025). *Práctica 3: Modelos de servicio y modelos de despliegue en la nube (Edición 2025)* \[Guía de práctica, Sistemas Distribuidos\]. Escuela Superior de Cómputo / UPIIZ.

Mell, P., & Grance, T. (2011). *The NIST definition of cloud computing* (NIST Special Publication 800-145). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-145

Microsoft. (s. f.). *Documentación de Azure*. Microsoft Learn. https://learn.microsoft.com/es-mx/azure/

Netflix. (2016). *Completing the Netflix cloud migration*. https://about.netflix.com/en/news/completing-the-netflix-cloud-migration

Verizon. (s. f.). *Verizon 5G Edge with AWS Wavelength*. https://www.verizon.com/business/products/5g/edge-computing/aws-wavelength-5g/
