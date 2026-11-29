# F1 · Arquitectura inicial de la mesa de ayuda

**Equipo 5 · Sistemas Distribuidos · 7CV1**

## Decisión de despliegue

Proponemos una nube pública, AWS, con un servidor virtual Linux de Amazon Lightsail en Norte de Virginia. El primer objetivo es demostrar un recorrido completo: abrir un ticket, asignarlo, resolverlo y consultar su notificación. Cotizamos esa configuración en la práctica 1 y contamos con un presupuesto mensual de seguimiento en AWS.

Elegimos infraestructura como servicio (IaaS). AWS opera el hardware y la virtualización. El equipo mantiene Linux, el servidor web, la API, la base de datos y sus respaldos. Azure también es viable gracias al crédito estudiantil. La cotización disponible para Azure incluye una base gestionada y un balanceador; representa otra arquitectura y requeriría una cotización equivalente para comparar proveedores por precio.

## Componentes y recorrido de un ticket

El navegador muestra la interfaz del solicitante o del personal de soporte. Proponemos Caddy como entrada HTTPS, FastAPI para las reglas del negocio y PostgreSQL como almacenamiento persistente. Para el piloto, los tres se alojarán en la misma instancia. El navegador solo se comunica con la entrada web.

```mermaid
flowchart TD
    U["Navegador · solicitante o soporte"]
    subgraph VM["AWS Lightsail · servidor Linux"]
        W["Caddy · interfaz web y entrada HTTPS"]
        A["FastAPI · tickets, permisos y avisos"]
        D[("PostgreSQL · tickets, historial y avisos")]
        W -->|"peticiones a /api"| A
        A -->|"transacción y consultas"| D
    end
    U -->|"HTTPS"| W
```

1. El solicitante registra una incidencia. La API valida su identidad y los campos, guarda el ticket abierto y devuelve el folio.
2. Un agente toma el ticket y registra la resolución. En una sola transacción, la API actualiza el estado, añade el historial y guarda un aviso dirigido al solicitante. Si falla la transacción, se puede reintentar sin dejar un cambio de estado sin su aviso.
3. Al consultar su bandeja, el solicitante ve la resolución y el aviso persistido. La API comprueba los permisos en cada consulta. El coordinador puede asignar casos a los agentes.

## Estimación del piloto

| Componente | Configuración cotizada o supuesto | USD por mes |
|---|---|---:|
| Instancia Lightsail | Linux, paquete de 1 GB de RAM, us-east-1, 730 h | 6.86 |
| Interfaz, API y PostgreSQL | En el servidor anterior, con el disco del paquete | Incluidos en esa estimación |
| **Total preliminar** | Antes de descuentos y créditos | **6.86** |

La exportación de AWS registra USD 6.862. El total mensual supera en USD 1.86 el presupuesto de aviso de USD 5. Antes de desplegar verificaremos el crédito disponible y las condiciones de facturación del paquete. El cálculo cubre una instancia; instantáneas, transferencia excedente, dominio y futuros recursos gestionados requerirán una estimación propia si se incorporan. [Exportación de AWS Pricing Calculator](costos/P1-Mesa-de-Ayuda.csv)

## Límites y evolución

La instancia única concentra las fallas: si se detiene, tanto la API como la base quedan fuera de servicio. Además, con 1 GB la API y PostgreSQL compiten por memoria. En F2 definiremos cómo medir latencia, errores y tiempo de entrega de avisos; si el piloto agota la memoria o incumple esos objetivos, volveremos a dimensionarlo.

En F3 separaremos persistencia y cómputo para demostrar partición y réplica. En F4 podremos distribuir solicitudes entre réplicas de la API detrás de un balanceador. Para F5 prevemos exponer solo la entrada web a usuarios, limitar los accesos administrativos y mantener credenciales fuera del repositorio. Esos cambios necesitarán pruebas y un diagrama actualizado en su propia fase.
