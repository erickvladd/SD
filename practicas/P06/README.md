# Práctica 6. Gestión de Máquinas Virtuales en la Nube

**Instituto Politécnico Nacional · Escuela Superior de Cómputo**
Ingeniería en Sistemas Computacionales · Academia de Sistemas Distribuidos

| | |
|---|---|
| **Materia** | Sistemas Distribuidos |
| **Alumnos** | Jesus Alberto Centeno Soto (boleta 2023630842)<br>Erik Vladimir Solís Alcántara<br>Roberto de Asís Pérez Ángeles |
| **Grupo** | 7CV1 |
| **Plan** | 2020 |
| **Fecha** | 27/10/26 |

## Contenido

- [1. Introducción](#1-introducción)
- [2. Actividad 1. Creación de tu primera VM en la nube](#2-actividad-1-creación-de-tu-primera-vm-en-la-nube)
- [3. Actividad 2. Redes virtuales y comunicación entre VMs](#3-actividad-2-redes-virtuales-y-comunicación-entre-vms)
- [4. Actividad 3. Respaldos y recuperación en la nube](#4-actividad-3-respaldos-y-recuperación-en-la-nube)
- [5. Actividad 4. Análisis comparativo: VMs en la nube entre proveedores](#5-actividad-4-análisis-comparativo-vms-en-la-nube-entre-proveedores)
- [6. Actividad 5. Ensayo integrador](#6-actividad-5-ensayo-integrador)
- [7. Conclusiones](#7-conclusiones)
- [8. Referencias](#8-referencias)

## 1. Introducción

El presente reporte documenta la Práctica 6 de la unidad de aprendizaje Sistemas Distribuidos (Unidad III, Servicios Distribuidos): gestión de máquinas virtuales en la nube. El objetivo es aprovisionar, conectar, proteger y respaldar máquinas virtuales en un proveedor de nube pública, y analizar de forma comparativa los servicios de cómputo de los principales proveedores y las tendencias que hoy transforman la gestión de infraestructura.

La guía de la práctica propone Oracle Cloud Infrastructure (OCI) como plataforma. Para esta entrega, las actividades prácticas se realizaron en **Microsoft Azure** (suscripción Azure for Students). Azure implementa los mismos conceptos de aprovisionamiento, red virtual, firewall, respaldos y almacenamiento de objetos, por lo que cada paso se adaptó con el servicio equivalente. La Tabla 1 resume esa equivalencia y todas las capturas corresponden al portal de Azure.

**Tabla 1.** Equivalencia de servicios entre la guía (OCI) y la implementación (Azure).

| **Concepto**                  | **OCI (guía)**                                              | **Azure (implementado)**                                    |
|-------------------------------|-------------------------------------------------------------|-------------------------------------------------------------|
| **Servicio de VMs**           | OCI Compute                                                 | Azure Virtual Machines                                      |
| **Tipo de instancia**         | Shape (A1.Flex, E2.1.Micro)                                 | Tamaño: Standard_B2pls_v2 (Arm), Standard_B2ats_v2 (x86)    |
| **Red virtual**               | VCN                                                         | Red virtual (VNet) vnet-practica6                           |
| **Subredes**                  | Subred pública y privada, tablas de rutas, Internet Gateway | subnet-publica y subnet-privada, rutas del sistema de Azure |
| **Firewall**                  | Security List / NSG                                         | Grupo de seguridad de red (NSG)                             |
| **Disco de arranque**         | Boot Volume                                                 | Disco del sistema operativo (Managed Disk)                  |
| **Respaldo del disco**        | Boot Volume Backup                                          | Instantánea (snapshot) y Azure Backup                       |
| **Imagen personalizada**      | Custom Image                                                | Imagen capturada de la VM (CaptureVM)                       |
| **Almacenamiento de objetos** | Object Storage (bucket)                                     | Blob Storage (cuenta de almacenamiento y contenedor)        |
| **Acceso remoto**             | SSH con llave (opc / ubuntu)                                | SSH con llave (azureuser)                                   |

## 2. Actividad 1. Creación de tu primera VM en la nube

### 2.1 Desarrollo y evidencias

**Paso 1 – Red virtual.** Se creó el grupo de recursos rg_practica6 en la región North Central US y la red virtual vnet-practica6 (10.0.0.0/16) con dos subredes: subnet-publica (10.0.0.0/24) y subnet-privada (10.0.1.0/24).

**Paso 2 – VM Arm.** Se creó vm-web-01 con Ubuntu 24.04 LTS, tamaño Standard_B2pls_v2 (Arm64, 2 vCPU, 4 GiB), IP pública 172.183.170.125 e IP privada 10.0.0.4, en la subred pública.

**Paso 3 – Conexión SSH.** Con el usuario azureuser se verificó el hardware con lscpu, free -h, df -h y uname -m. El resultado confirma una máquina aarch64 con procesador Neoverse-N1, 2 CPU y 3.8 GiB de memoria (Figura 2).

**Paso 4 – Servidor web.** Se instaló nginx y se habilitó el servicio. Para publicarlo se agregó en el NSG la regla de entrada Allow-HTTP-80 (prioridad 310, TCP 80, origen cualquiera), equivalente a la regla en la Security List de OCI (Figura 3). Con ella, la página de bienvenida de nginx responde desde el navegador (Figura 4).

**Paso 5 – Segunda VM.** Se creó vm-backend-01 con tamaño Standard_B2ats_v2 (x86_64, 2 vCPU, 1 GiB) en la subred privada, sin IP pública (IP privada 10.0.1.4).

![Figura 1. Consola de Azure con vm-backend-01 y vm-web-01 en estado «En ejecución» (grupo de recursos rg_practica6, North Central US).](../../evidencias/P06/A1_1.png)

**Figura 1.** Consola de Azure con vm-backend-01 y vm-web-01 en estado «En ejecución» (grupo de recursos rg_practica6, North Central US).

![Figura 2. Sesión SSH en vm-web-01 con la salida de lscpu, free -h, df -h y uname -m (aarch64).](../../evidencias/P06/A1_2.png)

**Figura 2.** Sesión SSH en vm-web-01 con la salida de lscpu, free -h, df -h y uname -m (aarch64).

![Figura 3. Configuración del NSG vm-web-01-nsg con las reglas de entrada SSH (22) y Allow-HTTP-80 (80).](../../evidencias/P06/A1_3.png)

**Figura 3.** Configuración del NSG vm-web-01-nsg con las reglas de entrada SSH (22) y Allow-HTTP-80 (80).

![Figura 4. Página «Welcome to nginx!» servida por vm-web-01 en http://172.183.170.125.](../../evidencias/P06/A1_4.png)

**Figura 4.** Página «Welcome to nginx!» servida por vm-web-01 en http://172.183.170.125.

### 2.2 Preguntas de reflexión

#### a) Diferencias entre la VM Arm y la x86, y por qué Oracle ofrece más Arm gratis

vm-web-01 (Standard_B2pls_v2) es una VM Arm64: lscpu reporta aarch64, procesador Neoverse-N1 (Ampere Altra), 2 CPU con un hilo por núcleo y 3.8 GiB de RAM visibles. vm-backend-01 (Standard_B2ats_v2) es x86_64, con los mismos 2 vCPU pero solo 1 GiB de RAM. Ambas son de la familia B (rendimiento por ráfagas), de modo que el rendimiento sostenido depende de los créditos de CPU; según Microsoft, la B2pls_v2 tiene un rendimiento base de 30 % por vCPU y puede llegar a 100 % mientras tenga créditos (Microsoft Learn, 2026). Así, la VM Arm ofrece cuatro veces más memoria con el mismo número de vCPU, y cada vCPU es un núcleo físico completo, mientras que en las B de AMD los vCPU son hilos de una configuración multihilo.

Una explicación razonable de por qué Oracle regala mucha más capacidad Arm que x86 es económica: los procesadores Ampere consumen menos energía por núcleo y permiten alojar más núcleos por servidor, de modo que cada núcleo Arm le cuesta menos que uno x86. Además, regalar Arm atrae desarrolladores y empuja a portar el software a esa arquitectura. La VM x86 Micro gratuita (1/8 de OCPU y 1 GB) es, en cambio, capacidad más escasa y cara de ofrecer. Azure sigue una lógica parecida: su cuenta gratuita incluye 750 horas de B2pts v2 (Arm) y de B2ats v2 (AMD) (Microsoft Azure, 2026).

#### b) Qué pasa sin la regla de ingreso y por qué «denegar todo»

Sin la regla del puerto 80, la página de nginx no cargaría: el navegador esperaría hasta agotar el tiempo de espera, aunque nginx estuviera activo en la VM. La Figura 3 muestra el motivo: además de las reglas explícitas de SSH (prioridad 300) y HTTP (310), el NSG incluye reglas predeterminadas, y la de prioridad 65500, DenyAllInBound, descarta todo el tráfico entrante que no esté permitido.

El modelo «denegar todo» es el principio de mínimo privilegio aplicado a la red: reduce la superficie de ataque, evita exponer un servicio por accidente (por ejemplo, una base de datos recién instalada) y obliga a abrir cada puerto de forma consciente y auditable. Cabe notar que la regla SSH aparece con un icono de advertencia porque permite el puerto 22 desde cualquier origen; en producción conviene limitarlo a una IP conocida o usar un bastión.

#### c) VM en la nube frente a VM en VirtualBox (Práctica 3)

Diferencias fundamentales:

- **Infraestructura e hipervisor:** en VirtualBox la VM usa los recursos de la computadora personal y un hipervisor Tipo 2; en la nube corre en un centro de datos del proveedor sobre un hipervisor Tipo 1, con hardware, energía y redundancia a cargo del proveedor.

- **Aprovisionamiento:** localmente se descarga una ISO y se instala el sistema paso a paso; en la nube se elige una imagen preconfigurada, un tamaño y una red, y la VM está en ejecución en uno o dos minutos.

- **Red, acceso y costo:** VirtualBox usa redes NAT o de solo anfitrión y consola gráfica local; en la nube la VM vive en una red virtual con IP pública o privada, firewall (NSG) y acceso por SSH con llaves, y se paga por uso o con créditos, con posibilidad de cambiar de tamaño sin comprar hardware.

Similitudes: en ambos casos se define la cantidad de vCPU, RAM y disco, y se obtiene un sistema operativo completo que se administra con los mismos comandos de Linux; y en ambos se pueden tomar instantáneas o clonar la VM para recuperar o replicar su estado.

## 3. Actividad 2. Redes virtuales y comunicación entre VMs

### 3.1 Desarrollo y evidencias

**Paso 1 – Topología de red.** La Tabla 2 documenta la red construida. Las subredes usan las rutas del sistema de Azure; la subred privada está aislada, sin IP pública ni NAT Gateway.

**Tabla 2.** Topología de red y reglas de seguridad de la práctica.

| **Elemento** | **Valor** |
|---|---|
| **Grupo de recursos y región** | rg_practica6, North Central US |
| **VNet** | vnet-practica6, CIDR 10.0.0.0/16 |
| **subnet-publica** | 10.0.0.0/24, contiene vm-web-01 (IP privada 10.0.0.4, IP pública 172.183.170.125, nginx en el puerto 80) |
| **subnet-privada** | 10.0.1.0/24, contiene vm-backend-01 (IP privada 10.0.1.4, sin IP pública, servicio SQLite en el puerto 5000) |
| **NSG vm-web-01-nsg (asociado a la interfaz de red)** | Entrada: 300 SSH TCP/22 Permitir<br>310 Allow-HTTP-80 TCP/80 Permitir<br>65000 AllowVnetInBound Permitir<br>65001 AllowAzureLoadBalancerInBound Permitir<br>65500 DenyAllInBound Denegar |
| **NSG vm-backend-01** | Entrada desde Internet: DenyAllInBound<br>Entrada desde la VNet: AllowVnetInBound |
| **Rutas** | Rutas del sistema de Azure; la subred privada no tiene salida a Internet |

**Paso 2 – Comunicación entre VMs.** Desde vm-web-01 se ejecutó ping -c 4 10.0.1.4 y se recibieron los 4 paquetes (0 % de pérdida, tiempo promedio de 0.961 ms), como muestra la Figura 5. No fue necesario crear reglas adicionales porque la regla predeterminada AllowVnetInBound permite el tráfico entre recursos de la misma red virtual. Después se copió la llave privada a vm-web-01 como ~/.ssh/azure_key, se aplicó chmod 600 y se abrió una sesión SSH a azureuser@10.0.1.4. La sesión confirma Ubuntu 24.04.5 LTS, hostname -I = 10.0.1.4 y uname -m = x86_64 (Figura 6).

**Paso 3 – Servicio en la subred privada.** En vm-backend-01 se creó el script db_server.py, un servidor HTTP en Python que consulta una base SQLite (practica6.db) y escucha en 0.0.0.0:5000; se ejecutó con nohup y ss -tlnp confirma que el puerto está en escucha. Desde vm-web-01, curl -i http://10.0.1.4:5000 devolvió HTTP/1.0 200 OK con un JSON que lista los dos registros de la base (Figura 7). Esto simula la arquitectura de dos capas: frontend público y backend privado.

**Paso 4 – Diagrama de arquitectura.** La Figura 8 muestra la VNet con su CIDR, las dos subredes, las VMs con sus IPs, los NSG con sus reglas principales y el flujo de tráfico desde Internet hasta el servicio de datos.

![Figura 5. Ping exitoso de vm-web-01 a vm-backend-01 (10.0.1.4): 4 enviados, 4 recibidos, 0 % de pérdida.](../../evidencias/P06/A2_1.png)

**Figura 5.** Ping exitoso de vm-web-01 a vm-backend-01 (10.0.1.4): 4 enviados, 4 recibidos, 0 % de pérdida.

![Figura 6. Conexión SSH de vm-web-01 a vm-backend-01 usando su IP privada; hostname -I = 10.0.1.4 y uname -m = x86_64.](../../evidencias/P06/A2_2.png)

**Figura 6.** Conexión SSH de vm-web-01 a vm-backend-01 usando su IP privada; hostname -I = 10.0.1.4 y uname -m = x86_64.

![Figura 7. Servicio de base de datos SQLite en vm-backend-01 (puerto 5000) consultado desde vm-web-01 con curl.](../../evidencias/P06/A2_3.png)

**Figura 7.** Servicio de base de datos SQLite en vm-backend-01 (puerto 5000) consultado desde vm-web-01 con curl.

![Figura 8. Diagrama de arquitectura de red en Azure: VNet, subredes pública y privada, NSG, VMs, IPs y flujo de tráfico.](../../evidencias/P06/A2_4.png)

**Figura 8.** Diagrama de arquitectura de red en Azure: VNet, subredes pública y privada, NSG, VMs, IPs y flujo de tráfico.

### 3.2 Preguntas de reflexión

#### a) Base de datos en subred privada y servidor web en subred pública

Una base de datos en una subred privada, sin IP pública, es inalcanzable desde Internet: solo las VMs de la propia red pueden llegar a ella, y el único camino pasa por el servidor web, que es el componente expuesto y vigilado. Un atacante tendría que comprometer primero la capa web y después pivotar, lo que añade una barrera. En nuestra topología, vm-backend-01 no tiene IP pública y su NSG deniega la entrada desde Internet.

Si la base estuviera en la subred pública con IP pública quedaría expuesta a escaneos de puertos, ataques de fuerza bruta, explotación de vulnerabilidades del motor y filtraciones por una regla mal configurada, y su protección dependería únicamente del firewall. Separar las capas también permite reglas distintas por capa (HTTP y SSH en la web, solo el puerto de la base desde la subred web en el backend) y facilita cumplir normas de protección de datos.

#### b) Security List frente a Network Security Group

En OCI, una Security List se asocia a una subred y aplica a todos los recursos de esa subred; un NSG se asocia a interfaces individuales y permite agrupar recursos por función sin importar la subred. Azure solo tiene NSG, pero puede asociarse a una subred o a una interfaz de red; en esta práctica vm-web-01-nsg está asociado a una interfaz de red («afecta a 0 subredes, 1 interfaces de red», Figura 3).

Se prefiere la regla a nivel de subred cuando todos los recursos comparten el mismo perfil de tráfico, por ejemplo una línea base para toda la subred privada. Se prefiere el NSG a nivel de instancia o grupo cuando recursos de la misma subred tienen necesidades distintas (web y caché en la misma subred), cuando se quiere referenciar grupos en lugar de rangos CIDR o cuando se busca mínimo privilegio por carga de trabajo. En la práctica se combinan. Ojo con la semántica: en OCI las reglas de Security Lists y NSG se suman (basta con que una permita el tráfico), mientras que en Azure, si hay un NSG en la subred y otro en la interfaz, el tráfico debe ser permitido por ambos.

#### c) VPC global de GCP frente a VPC/VNet/VCN regional

En Google Cloud la VPC es un recurso global: una sola red contiene subredes en cualquier región y las VMs de regiones distintas se comunican por IP privada sin configuración adicional. En AWS, Azure y OCI la red virtual es regional, y conectar dos regiones exige peering o gateways (VPC peering, VNet peering global, Remote Peering Gateway en OCI). Nuestra red vnet-practica6 existe solo en North Central US.

El modelo global simplifica las arquitecturas multirregión, reduce el número de redes por administrar y unifica las políticas de firewall; en contraparte, amplía el alcance de un error de configuración y ofrece menos aislamiento natural entre regiones. El modelo regional da aislamiento, control de residencia de datos y conectividad explícita; en contraparte, complica el diseño multirregión (peerings, rutas, planes de direccionamiento sin traslapes) y multiplica los objetos por administrar.

## 4. Actividad 3. Respaldos y recuperación en la nube

### 4.1 Desarrollo y evidencias

**Paso 1 – Respaldo manual del disco de arranque.** Se creó la instantánea completa snap-vm-web-01-full a partir del disco del sistema de vm-web-01: tipo «Completo», 30 GiB, almacenamiento LRS de HDD estándar, generación 2, arquitectura Arm64, cifrada con clave administrada por la plataforma; estado de aprovisionamiento Succeeded y 100 % de finalización (Figura 9).

**Paso 2 – Política de respaldo automático.** Se habilitó la protección de vm-web-01 con Azure Backup. La implementación ConfigureProtection finalizó correctamente (Figura 10), lo que deja a la VM protegida con una política de respaldo programado, equivalente a las políticas Bronze, Silver y Gold de OCI.

**Paso 3 – Imagen personalizada.** Se capturó una imagen de la VM (implementación Microsoft.Compute-CaptureVM completada, Figura 11) y con ella se creó vm-web-02. Al abrir su IP pública (52.162.179.71), nginx ya estaba instalado y funcionando (Figura 12), lo que confirma que la imagen conserva el sistema operativo con su software.

**Paso 4 – Almacenamiento de objetos.** Se creó la cuenta de almacenamiento stpractica6jesus2026 con el contenedor mi-bucket (equivalente al bucket de OCI) y se cargó el archivo logs/syslog-20261208.log, de 340.2 KiB, tipo blob en bloques, disponible (Figura 13).

![Figura 9. Instantánea snap-vm-web-01-full (tipo completo, 30 GiB) del disco del sistema de vm-web-01.](../../evidencias/P06/A3_1.png)

**Figura 9.** Instantánea snap-vm-web-01-full (tipo completo, 30 GiB) del disco del sistema de vm-web-01.

![Figura 10. Implementación ConfigureProtection completada: protección de vm-web-01 con una política de respaldo automático.](../../evidencias/P06/A3_2.png)

**Figura 10.** Implementación ConfigureProtection completada: protección de vm-web-01 con una política de respaldo automático.

![Figura 11. Captura de la VM como imagen (Microsoft.Compute-CaptureVM) completada.](../../evidencias/P06/A3_3.png)

**Figura 11.** Captura de la VM como imagen (Microsoft.Compute-CaptureVM) completada.

![Figura 12. vm-web-02, creada desde la imagen, sirve la página de nginx en 52.162.179.71 sin reinstalar el software.](../../evidencias/P06/A3_4.png)

**Figura 12.** vm-web-02, creada desde la imagen, sirve la página de nginx en 52.162.179.71 sin reinstalar el software.

![Figura 13. Contenedor mi-bucket en Blob Storage con el archivo logs/syslog-20261208.log cargado.](../../evidencias/P06/A3_5.png)

**Figura 13.** Contenedor mi-bucket en Blob Storage con el archivo logs/syslog-20261208.log cargado.

### 4.2 Preguntas de reflexión

#### a) Respaldo del volumen de arranque frente a imagen personalizada

Un respaldo o instantánea del disco de arranque captura el estado del disco en un instante (snap-vm-web-01-full, 30 GiB, tipo completo) y sirve sobre todo para recuperar: volver a un punto anterior tras un error, una actualización fallida o un ataque; puede ser incremental y automatizarse con políticas de retención. Una imagen personalizada captura el sistema operativo con su configuración y software para usarse como plantilla y sirve para clonar: en la práctica, vm-web-02 arrancó desde la imagen con nginx ya instalado (Figura 12).

Se usa el respaldo para proteger y retener puntos de recuperación (diarios, semanales o mensuales) de una VM concreta; se usa la imagen para desplegar varias VMs idénticas, para autoescalado y para replicar un entorno en otra región.

#### b) Estrategia de recuperación ante desastres (DR)

Para una aplicación crítica combinaría varias capas. (1) Replicación continua de la VM a otra región (Azure Site Recovery, o copias entre regiones en OCI) para un RPO de minutos y un RTO menor a una hora. (2) Respaldos programados con retención diaria, semanal y mensual (equivalente a la política Gold de OCI), con copia en otra región o almacenamiento geo-redundante, para recuperarse de corrupción de datos o ransomware con un RPO de 24 horas. (3) Imágenes personalizadas versionadas y la infraestructura descrita como código (OpenTofu o Terraform), para reconstruir el entorno completo en otra región en pocas horas. (4) Datos de aplicación, bases y registros en almacenamiento de objetos con replicación entre regiones. En México, OCI permite incluso un DR dentro del país (Querétaro y Monterrey).

El RPO (Recovery Point Objective) indica cuánta información se puede perder, y depende de la frecuencia de la última copia; el RTO (Recovery Time Objective) indica cuánto tiempo puede estar fuera de servicio la aplicación. Ambos los define el negocio: por ejemplo, un servicio financiero puede exigir RPO de 5 minutos y RTO de 1 hora, mientras que un sistema interno tolera RPO de 24 horas y RTO de 8 horas. Además, la restauración debe probarse periódicamente.

#### c) Object Storage frente a Block Storage para respaldos

- **Costo:** el almacenamiento de objetos suele costar menos por GB y ofrece niveles según la frecuencia de acceso (en la Figura 13 el blob aparece en nivel «Frecuente»; existen niveles esporádico y de archivo); el de bloques se paga por la capacidad aprovisionada aunque esté vacía.

- **Durabilidad:** Azure documenta 11 nueves de durabilidad para almacenamiento localmente redundante (LRS) y 16 nueves para geo-redundante (GRS) (Microsoft Azure, s. f.); un disco de bloques depende de la replicación del propio volumen.

- **Accesibilidad:** los objetos se acceden por API HTTP(S) desde cualquier servicio o lugar, de forma independiente de la VM; un volumen de bloques se adjunta a una VM y requiere montarse.

- **Escenarios de uso:** objetos para respaldos, registros, archivos y datos fríos; bloques para el sistema operativo y bases de datos que necesitan baja latencia y alto IOPS.

## 5. Actividad 4. Análisis comparativo: VMs en la nube entre proveedores

### 5.1 Tablas comparativas

Los datos se investigaron en fuentes oficiales y de analistas (ver Referencias). Los precios son de lista, on-demand, Linux, a 730 horas por mes, en la región de referencia de cada proveedor, y pueden variar.

**Tabla 3.** Comparativa de servicios de VMs entre proveedores (Tabla 1 de la guía).

| **Criterio** | **AWS EC2** | **Azure VMs** | **GCP Compute Engine** | **OCI Compute** |
|---|---|---|---|---|
| **Market share (Synergy, Q4 2025)** | 28 % | 21 % | 14 % | ≈3 % (proveedor tier 2; dato de 2025) |
| **Procesador ARM propio** | Graviton4 (Neoverse V2) | Cobalt 100 (Neoverse N2); también Ampere Altra (serie Bpsv2, usada en esta práctica) | Axion (Neoverse V2); VMs C4A disponibles desde oct. 2024 | Sin silicio propio; ofrece Ampere Altra (A1) y AmpereOne (A2) |
| **VM más pequeña gratis** | t3.micro o t4g.micro (2 vCPU, 1 GiB) con el plan gratuito por créditos (hasta US\$200, 6 meses) para cuentas nuevas desde el 15-jul-2025 | B2pts v2 (Arm) y B2ats v2 (AMD): 2 vCPU, 1 GiB; 750 h cada una durante 12 meses | e2-micro (1 GB) siempre gratis, 1 instancia por mes en regiones elegibles de EE. UU. | E2.1.Micro (1/8 OCPU, 1 GB), 2 siempre gratis; además A1.Flex hasta 4 OCPU y 24 GB |
| **SLA de disponibilidad** | 99.99 % (región, 2+ AZ)<br>99.5 % (instancia única) | 99.99 % (2+ VMs en zonas distintas)<br>99.95 % (conjunto de disponibilidad)<br>99.9 % (VM única con Premium SSD); 95 % con HDD estándar | 99.99 % (multizona)<br>99.5 % (instancia única) | 99.99 % (entre dominios de disponibilidad)<br>99.95 % (entre dominios de falla)<br>99.9 % (instancia única) |
| **Costo mensual 2 vCPU / 8 GiB (on-demand)** | m7i.large, us-east-1: US\$0.1008/h ≈ **US\$73.6** | D2s_v5, East US: US\$0.096/h ≈ **US\$70.1** | e2-standard-2, us-central1: US\$0.067/h ≈ **US\$48.9** | E4.Flex, 1 OCPU (2 vCPU) + 8 GB: US\$0.037/h ≈ **US\$27.0** |
| **Región en México** | México (Central), mx-central-1, Querétaro; 2025; 3 AZ | Mexico Central, Querétaro; GA mayo 2024; 3 AZ | northamerica-south1, Querétaro; dic. 2024; 3 zonas | Querétaro (2022) y Monterrey (2023): 2 regiones |
| **Herramienta IaC nativa** | CloudFormation (y CDK) | Plantillas ARM y Bicep | Infrastructure Manager (basado en Terraform); Deployment Manager sin soporte desde el 1-abr-2026 | Resource Manager (Terraform administrado) |
| **VMs confidenciales** | Nitro Enclaves; AMD SEV-SNP en instancias AMD seleccionadas | DCasv5/ECasv5 y serie v6 (AMD SEV-SNP), DCesv6 (Intel TDX), GPU H100 confidencial | Confidential VMs (AMD SEV/SEV-SNP, Intel TDX) | Confidential Computing con AMD SEV en shapes AMD |
| **Instancias GPU (IA)** | P5 (H100), P5e/P5en (H200), P6-B200 (GA mayo 2025), P6e-GB200 | ND H100 v5, ND H200 v5, familia ND con GB200 (Blackwell) | A3 (H100), A3 Ultra (H200), A4 (B200) | BM.GPU.H100.8, BM.GPU.H200.8 y generación Blackwell |
| **Kubernetes gestionado** | EKS | AKS | GKE | OKE |

Nota: algunas fechas del marco teórico de la guía difieren de las fuentes oficiales consultadas. Azure Mexico Central estuvo disponible en mayo de 2024 (no en 2023), la región de AWS en México abrió en 2025 y Oracle abrió Querétaro en 2022 y Monterrey en 2023 (no en 2024). Además, en las VMs de esta práctica el disco es HDD estándar, por lo que el SLA de una VM única en Azure sería de 95 %.

**Tabla 4.** Tendencias emergentes en gestión de VMs cloud (Tabla 2 de la guía).

| **Pregunta** | **Respuesta investigada** |
|---|---|
| **¿Qué procesador ARM propio lanzó Google para Compute Engine en 2024 y cómo se llama?** | **Axion**, la primera CPU personalizada de Google basada en Arm, con núcleos Neoverse V2. Se anunció en abril de 2024 (Google Cloud Next ’24) y su primera serie de VMs, **C4A**, llegó a disponibilidad general el 30 de octubre de 2024. |
| **¿Qué ventaja ofrece AMD SEV-SNP sobre el cifrado de datos en reposo tradicional?** | El cifrado en reposo protege el disco cuando los datos están almacenados; SEV-SNP protege los **datos en uso**: cifra la memoria de cada VM con una clave que gestiona el procesador y agrega protección de integridad y atestación remota. Así, ni el hipervisor ni el operador del proveedor pueden leer o modificar la memoria de la VM. |
| **¿Qué es CoreWeave y por qué su crecimiento ha sido extraordinario en 2025-2026?** | Proveedor de nube especializado en GPU para IA (una «neocloud») fundado en 2017 y cotizado en Nasdaq (CRWV) desde marzo de 2025. En 2025 ingresó US\$5,130 millones (+168 %) y su cartera contratada llegó a US\$66,800 millones. Synergy lo ubica entre los diez mayores proveedores, con más de US\$1,500 millones de ingresos trimestrales, impulsado por la demanda de GPU para entrenar y ejecutar modelos de IA generativa. |
| **¿Qué es OpenTofu y por qué surgió como alternativa a Terraform?** | Es un fork de Terraform bajo la Linux Foundation, con licencia MPL 2.0. Surgió porque el 10 de agosto de 2023 HashiCorp cambió la licencia de Terraform de MPL a Business Source License (BSL), que no es de código abierto. La comunidad pidió revertirlo, no hubo respuesta y creó el fork a partir de Terraform 1.5.7; la Linux Foundation lo aceptó el 20 de septiembre de 2023. |
| **¿Cuántas regiones cloud de los «Big 4» existen en México?** | **5 regiones**: AWS México (Central) en Querétaro, Azure Mexico Central en Querétaro, Google northamerica-south1 en Querétaro y dos de Oracle (Querétaro y Monterrey). Según las fuentes consultadas, no se han añadido otras desde su apertura. |
| **Arquitecto cloud de una fintech mexicana con datos bancarios: ¿qué proveedor y región elegirías?** | Elegiría **Oracle OCI con Querétaro como región principal y Monterrey como región de recuperación**.<br>**Latencia:** ambas regiones están en México, por lo que el tráfico de los usuarios no sale del país (la guía cita menos de 5 ms frente a unos 40 ms hacia Virginia).<br>**Cumplimiento:** las fintech y la banca están sujetas al marco de la CNBV (Ley Fintech y sus disposiciones), que regula la contratación de servicios con terceros y exige continuidad operativa; OCI es el único de los cuatro con dos regiones en el país, lo que permite un DR sin sacar los datos de México. La LFPDPPP no impone residencia general, pero los contratos y el regulador sí pueden hacerlo. Oracle y Google publican guías de cumplimiento con la CNBV.<br>**Costo:** OCI fue el más barato en la Tabla 3 (≈US\$27 frente a US\$49 a US\$74) y tiene precios uniformes entre regiones.<br>**Riesgos:** su ecosistema de servicios administrados y su mercado son menores que los de AWS y Azure; si la fintech depende de ellos, AWS México (Central) o Azure Mexico Central son alternativas válidas, con DR multi-AZ y un análisis aparte para replicar fuera del país. |

### 5.2 Preguntas de análisis

#### a) Estrategia multi-cloud

Según Flexera, 86 % de las organizaciones usa multi-cloud (Equinix, 2026, citando el reporte 2025), cifra cercana al 87 % de la guía. **Ventajas:** evita depender de un solo proveedor, mejora la resiliencia, permite elegir lo mejor de cada nube (por ejemplo, GPU en una y bases de datos en otra), da poder de negociación y ayuda a cubrir requisitos de residencia, como las dos regiones de Oracle en México. **Desventajas:** mayor complejidad operativa y de seguridad (identidades y políticas distintas), necesidad de personal con habilidades en varias plataformas, costos de transferencia de datos entre nubes y gobernanza más difícil; Flexera reconoce además que muchas veces el multi-cloud aparece por fusiones o equipos aislados y no por una estrategia deliberada.

Herramientas para gestionarlo:

- **Terraform / OpenTofu:** se describe la infraestructura de forma declarativa en archivos HCL; cada nube se maneja con un proveedor (plugin) que traduce el código a las llamadas de su API. El flujo es init, plan (muestra qué cambiará) y apply, y un archivo de estado guarda lo que existe. Con los mismos comandos se crean recursos en AWS, Azure, GCP y OCI.

- **Kubernetes:** orquesta contenedores con la misma API en cualquier nube, ya sea con los servicios gestionados (EKS, AKS, GKE, OKE) o con clústeres propios. La aplicación se empaqueta una vez y el scheduler decide en qué nodos corre.

- **Ansible:** automatiza la configuración del software dentro de las VMs (instalar nginx, aplicar parches) mediante playbooks por SSH, de forma independiente del proveedor.

#### b) Arm frente a x86

Se benefician más de Arm las cargas escalables y sin dependencias de binarios x86: servidores web y de aplicaciones, microservicios y contenedores, bases de datos de código abierto y cachés, CI/CD, procesamiento de video y la inferencia de IA en CPU. Google reporta hasta 30 % mejor precio-rendimiento en MySQL y 35 % en Redis con sus VMs C4A frente a VMs comparables (Google Cloud, 2024). En la práctica, nginx se instaló en la VM aarch64 con el mismo procedimiento que en x86. Siguen requiriendo x86 el software propietario sin compilación para Arm, las aplicaciones de Windows tradicionales (.NET Framework y similares), las bibliotecas con optimizaciones específicas de x86 (como instrucciones AVX) y algunos productos comerciales con soporte solo en esa arquitectura.

Antes de migrar, el ingeniero debe: inventariar dependencias y bibliotecas nativas y confirmar que existen versiones aarch64; reconstruir las imágenes de contenedor como multiarquitectura; adaptar los pipelines de CI/CD; hacer pruebas de rendimiento y de carga con datos reales; revisar licencias y soporte del fabricante; y planear la reversa, por ejemplo manteniendo un grupo x86 en paralelo durante la transición.

#### c) Modelos de precios: GCP frente a AWS

**GCP:** descuentos por uso sostenido automáticos de hasta 30 % en las familias elegibles (la serie E2 no los recibe), descuentos por compromiso (CUD) de hasta 55 % en general y 70 % en memoria optimizada, tipos de máquina personalizados y Spot VMs con hasta 91 % de descuento (Google Cloud, 2026). **AWS:** instancias reservadas y Savings Plans con hasta 72 % de descuento con 1 o 3 años de compromiso, y Spot Instances con hasta 90 % (Amazon Web Services, 2022).

Con los datos de la Tabla 3: la m7i.large de AWS cuesta US\$73.58 al mes on-demand, US\$45.42 con reserva a 1 año y US\$29.06 a 3 años; la e2-standard-2 de GCP cuesta US\$48.92 on-demand, US\$30.82 con CUD a 1 año y US\$22.01 a 3 años. **Para una startup**, GCP resulta más conveniente: su precio base es menor, no exige planear ni comprometerse por adelantado, factura por segundo y los tipos personalizados evitan sobredimensionar, además de poder usar Spot en cargas tolerantes a fallas. **Para una empresa grande con cargas predecibles**, AWS ofrece el mayor porcentaje de ahorro (hasta 72 %) y Savings Plans que se aplican entre familias y regiones, lo que facilita comprometer grandes volúmenes; aun así, en este ejemplo el precio final de GCP con CUD a 3 años sigue siendo menor en términos absolutos, por lo que la decisión depende de la familia de instancias, la región y el nivel de compromiso, y conviene cotizar ambos.

## 6. Actividad 5. Ensayo integrador

### 6.1 Ensayo

#### De la consola web a la infraestructura autónoma: cómo la IA está transformando la gestión de VMs en la nube

Hace unas décadas, tener un servidor significaba comprar una máquina, instalarla en un rack y esperar semanas para usarla. En esta práctica, en cambio, bastaron unos minutos en la consola de Azure para tener dos máquinas virtuales, una red con subredes pública y privada, un firewall y respaldos. Esa velocidad es el resultado de décadas de abstracción progresiva, y hoy una nueva capa, la inteligencia artificial, está cambiando tanto lo que se ejecuta en las VMs como la manera de administrarlas. Este ensayo recorre esa evolución, analiza el efecto de la IA generativa en la demanda y la oferta de infraestructura, discute la nube soberana en México y plantea el papel del ingeniero del IPN en este ecosistema.

#### Una historia de abstracción progresiva

La gestión de infraestructura ha avanzado en cuatro etapas. Primero estuvieron los servidores físicos administrados a mano: cada aplicación exigía hardware propio, cableado y mantenimiento. Después llegó la virtualización con consolas web, que desacopló el sistema operativo del hardware y permitió crear una VM con un asistente gráfico, tal como lo hicimos en VirtualBox y luego en el portal de Azure. La tercera etapa fue la infraestructura como código (IaC): herramientas como Terraform y su alternativa abierta OpenTofu describen la red, las VMs y las reglas de seguridad en archivos versionables que se reproducen con un comando. La consolidación de este modelo se nota incluso en los proveedores: Google dejó de dar soporte a Deployment Manager el 1 de abril de 2026 y dirige a sus usuarios hacia Infrastructure Manager, que ejecuta configuraciones de Terraform (Google Cloud, 2026). La cuarta etapa, todavía en formación, es la infraestructura autónoma asistida por IA, con prácticas de AIOps y FinOps que recomiendan o aplican cambios de tamaño, escalado y apagado de recursos. El patrón es claro: en cada etapa el ingeniero deja de manipular el detalle (cables, hipervisores, clics) para expresar una intención, por ejemplo «esta aplicación necesita dos nodos, alta disponibilidad y un presupuesto», y una capa inferior se encarga de cumplirla.

#### La IA generativa: demanda y oferta

La IA generativa afecta a la nube por dos lados. Por la demanda, es el principal motor del crecimiento: Synergy Research Group (2026) estima que el gasto en servicios de infraestructura en la nube llegó a 119,100 millones de dólares en el cuarto trimestre de 2025 y a 419,000 millones en todo el año, con un crecimiento de 30 % que atribuye principalmente a la GenAI. Esa demanda impulsa instancias con GPU cada vez más potentes, como las P6-B200 de AWS con GPU NVIDIA Blackwell (Amazon Web Services, 2025a), y el ascenso de las «neoclouds»: CoreWeave cerró 2025 con 5,130 millones de dólares de ingresos, 168 % más que el año anterior, y una cartera contratada de 66,800 millones (CoreWeave, 2026). Por la oferta, la infraestructura se vuelve más eficiente y más inteligente. Los procesadores Arm propios, como Axion de Google, cuyas VMs C4A llegaron a disponibilidad general en octubre de 2024, prometen mejor relación precio-rendimiento en cargas generales (Google Cloud, 2024). Además, la IA también administra la nube: los recomendadores de tamaño, los modelos que predicen fallas y el escalado automático ya sugieren o aplican ajustes que antes hacía una persona. Sin embargo, la automatización no resuelve por sí sola el costo: el informe 2026 de Flexera estima que se desperdicia 29 % del gasto en IaaS y PaaS, el primer aumento en cinco años, y que 47 % de las grandes empresas está creando equipos o líderes de gobernanza de IA (Flexera, 2026).

#### Nube soberana y el caso de México

La nube soberana plantea que los datos y la operación de la infraestructura permanezcan bajo la jurisdicción del país al que pertenecen. En México la conversación cobró fuerza con la llegada de regiones locales: Oracle abrió Querétaro en 2022 y Monterrey en 2023, Microsoft puso en operación Mexico Central en Querétaro en 2024 (Microsoft, 2024), Google Cloud abrió su región también en Querétaro en diciembre de 2024 y AWS inauguró la suya en 2025, con la garantía de que el contenido almacenado en la región no sale de México salvo que el cliente decida moverlo (Amazon Web Services, 2025b). Para fintech, salud y gobierno esto significa menor latencia y la posibilidad de cumplir políticas internas o sectoriales de residencia de datos. Conviene matizar, sin embargo: según IT Masters Mag (2026), la LFPDPPP no impone una obligación general de residencia de datos a los particulares, de modo que la exigencia depende de la regulación sectorial y de los contratos. En el sector público, la Agencia de Transformación Digital y Telecomunicaciones presenta Nube MX como infraestructura nacional para que las instituciones federales migren sus sistemas a la nube pública (Agencia de Transformación Digital y Telecomunicaciones, 2026). Además, soberanía no es solo ubicación física: incluye quién opera la plataforma, quién controla las llaves de cifrado y qué ley puede obligar a entregar la información, por lo que las VMs confidenciales y la gestión propia de claves complementan a las regiones locales.

#### El papel del ingeniero del IPN en los próximos cinco años

En este panorama, el ingeniero en Sistemas Computacionales del IPN no será quien haga clic en una consola, sino quien diseñe, automatice y gobierne la infraestructura. Cinco habilidades parecen decisivas: (1) dominar IaC con Terraform u OpenTofu y flujos de CI/CD, porque la infraestructura se versiona como software; (2) conocer contenedores y Kubernetes y construir imágenes multiarquitectura, ya que cada vez más cargas se mueven entre x86 y Arm; (3) seguridad en la nube: redes segmentadas como la de esta práctica, mínimo privilegio, cifrado y cómputo confidencial; (4) FinOps y observabilidad, para explicar y reducir el costo de cada decisión técnica; y (5) criterio para usar la IA como copiloto sin delegar la responsabilidad, verificando los cambios antes de aplicarlos. A esto se suma una ventaja local: formar ingenieros que entiendan la regulación mexicana y las regiones de Querétaro y Monterrey permite que empresas y gobierno adopten la nube con cumplimiento y a costos controlados.

#### Conclusión

La gestión de VMs pasó de ser una tarea manual y local a una disciplina de diseño de sistemas distribuidos con apoyo de IA. La práctica mostró el extremo más básico de esa cadena, crear, conectar y respaldar VMs desde una consola, y el análisis de las tendencias indica que ese conocimiento sigue siendo la base: solo quien entiende redes, discos, seguridad y costos puede formular bien la intención que las herramientas de IaC y de IA ejecutarán después.

## 7. Conclusiones

### 7.1 Jesus Alberto Centeno Soto

Lo que más me dejó esta práctica fue ver cuántas decisiones de diseño caben en unos minutos de aprovisionamiento. Crear vm-web-01 sobre Arm64 y vm-backend-01 sobre x86_64 en la misma red me mostró que la arquitectura del procesador ya no es un obstáculo: nginx se instaló en aarch64 igual que en cualquier otro servidor. Lo más valioso fue entender la red: el ping a 10.0.1.4 con un promedio de 0.961 ms, la conexión SSH entre VMs y la respuesta JSON del servicio en el puerto 5000 comprobaron que una subred privada es útil precisamente porque no se puede alcanzar desde Internet. También quedó claro que la regla de denegación por defecto explica por qué, sin abrir el puerto 80, no habría página. Me llevo el hábito de dibujar la topología antes de construirla.

### 7.2 Roberto de Asís Pérez Ángeles

Mi principal aprendizaje fue la diferencia entre tener una VM y tener una VM recuperable. Con la instantánea completa de 30 GiB, la protección con Azure Backup y la imagen capturada que permitió levantar vm-web-02 con nginx ya instalado, comprobé que cada herramienta resuelve un problema distinto: volver a un punto anterior, automatizar la retención o clonar rápido. Me llamó la atención que el disco de las VMs fuera HDD estándar, porque el SLA de una sola VM depende del tipo de disco (95 % con HDD estándar frente a 99.9 % con Premium SSD), un detalle que en producción cambiaría el diseño. En seguridad, la regla SSH abierta a cualquier origen, marcada con advertencia, me recordó restringir el acceso. El archivo syslog en el contenedor mi-bucket mostró que respaldos y registros deben vivir fuera de la VM. Recomiendo definir RPO y RTO antes de elegir herramientas y probar la restauración con regularidad.

### 7.3 Erik Vladimir Solís Alcántara

Al completar las tablas de la Actividad 4 vi que los cuatro proveedores resuelven lo mismo con nombres distintos, y que las diferencias reales están en el precio, el SLA, el silicio propio y la presencia regional. Para una VM de 2 vCPU y 8 GiB, el costo mensual de lista va de unos 27 dólares en OCI a unos 74 en AWS, un contraste que justifica comparar antes de elegir. Me sorprendió que México ya tenga cinco regiones de los cuatro grandes (cuatro en Querétaro y una en Monterrey) y que la residencia de datos dependa más de la regulación sectorial y de los contratos que de una obligación general. También entendí por qué la infraestructura como código es el siguiente paso: hacer clic en la consola sirve para aprender, pero no escala, y el retiro de Deployment Manager junto con el nacimiento de OpenTofu muestran que el ecosistema converge en Terraform. Mi reto es combinar IaC, FinOps y criterio crítico al usar IA.

## 8. Referencias

Amazon Web Services. (2022). *Amazon Compute Service Level Agreement*. <https://aws.amazon.com/ec2/sla/>

Amazon Web Services. (2025, 16 de julio). *AWS Free Tier now offers \$200 in credits and 6-month free plan to explore AWS at no cost*. <https://aws.amazon.com/about-aws/whats-new/2025/07/aws-free-tier-credits-month-free-plan>

Equinix. (2026, 13 de enero). *From multiple clouds to multicloud: The next evolution in AI networking* \[cita el Flexera 2025 State of the Cloud Report\]. <https://blog.equinix.com/blog/2026/01/13/from-multiple-clouds-to-multicloud-the-next-evolution-in-ai-networking/>

Flexera. (2025). *2025 State of the Cloud Report*. <https://resources.flexera.com/web/pdf/Flexera-State-of-the-Cloud-Report-2025.pdf>

Google Cloud. (2024). *Introducing Google Axion Processors, our new Arm-based CPUs*. <https://cloud.google.com/blog/products/compute/introducing-googles-new-arm-based-cpu>

Google Cloud. (2024). *¡Hola México! Querétaro da la bienvenida a la nueva región de Google Cloud*. <https://blog.google/intl/es-419/actualizaciones-de-producto/en-la-nube/region-cloud-mexico-nueva/>

Google Cloud. (2026). *Committed use discounts overview* y *Compute Engine pricing*. <https://docs.cloud.google.com/compute/docs/instances/committed-use-discounts-overview>

Google Cloud. (s. f.). *Cumplimiento de la CNBV en México*. <https://cloud.google.com/security/compliance/cnbv-mexico>

Microsoft. (2024, 7 de mayo). *General availability: Microsoft Azure now available from new cloud region in Mexico* \[Azure Updates\]. <https://azure.microsoft.com/de-de/updates/general-availability-microsoft-azure-now-available-from-new-cloud-region-in-mexico/>

Microsoft Azure. (2026). *Azure free account: servicios gratuitos*. <https://azure.microsoft.com/en-ca/pricing/free-services>

Microsoft Azure. (s. f.). *Azure availability zones*. <https://azure.microsoft.com/global-infrastructure/availability-zones/>

Microsoft Azure. (s. f.). *Reliability with Microsoft Azure* \[Infografía\]. <https://azure.microsoft.com/mediahandler/files/resourcefiles/infographic-reliability-with-microsoft-azure/InfographicRC2.pdf>

Microsoft Learn. (2026). *Bpsv2-series: Arm-based burstable virtual machines (Ampere Altra)*. <https://learn.microsoft.com/en-us/azure/virtual-machines/bpsv2-arm>

Microsoft Learn. (2026). *Azure confidential VM options*. <https://learn.microsoft.com/azure/confidential-computing/virtual-machine-options>

Oracle. (2023). *Oracle, en alianza con TELMEX-Triara, se convierte en el único proveedor de nube a hiperescala con dos regiones en México*. <https://blogs.oracle.com/oracle-latinoamerica/oracle-en-alianza-con-telmex-triara-se-convierte-en-el-unico-proveedor-de-nube-a-hiperescala-con-dos-regiones-en-mexico>

Oracle. (2026). *Oracle Cloud Infrastructure Service Level Agreement (SLA)*. <https://www.oracle.com/cloud/sla/>

Oracle. (2026). *OCI Price List*. <https://www.oracle.com/cloud/price-list/>

Oracle. (2023). *CNBV Fintech contract checklist*. <https://oracle.com/a/ocom/docs/contract-checklist-cnbv-fintech.pdf>

OpenTofu. (2023). *The OpenTF Manifesto*. <https://opentofu.org/manifesto>

TechTarget. (2025). *Beyond Stargate: Oracle OCI ups cloud infrastructure appeal*. <https://www.techtarget.com/searchCloudComputing/news/366631471/Beyond-Stargate-Oracle-OCI-ups-cloud-infrastructure-appeal>

Precios de lista on-demand (Linux) consultados en 2026: AWS m7i.large https://calculator.holori.com/aws/ec2/m7i.large; Azure D2s_v5 <https://www.azurespeed.com/AzureVmPricing/Standard_D2s_v5> ; GCP e2-standard-2 <https://calculator.holori.com/gcp/vm/e2-standard-2> ; OCI <https://www.oracle.com/cloud/price-list/>.

### 8.1 Referencias del ensayo

Agencia de Transformación Digital y Telecomunicaciones. (2026). *Nube MX: Mexico’s National Public Cloud Infrastructure* \[Nominación a los WSIS Prizes 2026\]. Unión Internacional de Telecomunicaciones. <https://www.itu.int/net4/wsis/stocktaking/Prizes/2027/Details/17735469286496328>

Amazon Web Services. (2025a, 15 de mayo). *Amazon EC2 P6-B200 instances powered by NVIDIA B200 GPUs now generally available* \[Anuncio\]. <https://aws.amazon.com/about-aws/whats-new/2025/05/amazon-ec2-p6-b200-instances-nvidia-b200-gpus>

Amazon Web Services. (2025b). *AWS expande su presencia en América Latina con nueva región en México* \[Entrada de blog\]. <https://aws.amazon.com/es/blogs/aws-spanish/aws-expande-su-presencia-en-america-latina-con-nueva-region-en-mexico>

CoreWeave, Inc. (2026, 26 de febrero). *CoreWeave reports strong fourth quarter and fiscal year 2025 results* \[Comunicado de prensa\]. <https://investors.coreweave.com/news/news-details/2026/CoreWeave-Reports-Strong-Fourth-Quarter-and-Fiscal-Year-2025-Results/>

Flexera. (2026, 18 de marzo). *Flexera finds cloud value is rising while AI waste grows* \[Comunicado de prensa sobre el 2026 State of the Cloud Report\]. <https://www.flexera.com/about-us/press-center/flexera-finds-cloud-value-is-rising-while-ai-waste-grows>

Google Cloud. (2024, 30 de octubre). *C4A VMs now GA: Our first custom Arm-based Axion CPU* \[Entrada de blog\]. <https://cloud.google.com/blog/products/compute/try-c4a-the-first-google-axion-processor>

Google Cloud. (2026). *Deployment Manager deprecations* \[Documentación\]. <https://docs.cloud.google.com/deployment-manager/docs/deprecations>

IT Masters Mag. (2026). *El mito detrás de la soberanía de los datos: ¿deben quedarse en México?* <https://www.itmastersmag.com/cloud/el-mito-detras-de-la-soberania-de-los-datos-deben-quedarse-en-mexico/>

Microsoft. (2024). *Microsoft launches its first hyper-scale cloud datacenter region in Mexico* \[Comunicado\]. News Center Latinoamérica. <https://news.microsoft.com/source/latam/company-news-es/microsoft-launches-its-first-hyper-scale-cloud-datacenter-region-in-mexico/>

Synergy Research Group. (2026). *GenAI helps drive quarterly cloud revenues to \$119 billion as growth rate jumped yet again in Q4*. <https://www.srgresearch.com/articles/genai-helps-drive-quarterly-cloud-revenues-to-119-billion-as-growth-rate-jumped-yet-again-in-q4>
