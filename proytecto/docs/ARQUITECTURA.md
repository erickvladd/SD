# Decisiones de arquitectura por fase

Fuentes de solo lectura: [convocatoria](https://drive.google.com/file/d/1opdtZ1OERtummh9OQcRwmfAEksvAeT6T/view), [README y bitácora](https://github.com/erickvladd/SD/tree/main/proytecto), [propuesta](https://github.com/erickvladd/SD/blob/main/proytecto/docs/propuesta.md), [F1](https://github.com/erickvladd/SD/blob/main/proytecto/docs/F1-arquitectura.md) y [F2](https://github.com/erickvladd/SD/blob/main/proytecto/docs/F2-sla-slo.md). El diseño se conserva como antecedente, sin redistribuir ni reemplazar sus archivos.

## F1 · referencia histórica

~~~mermaid
flowchart TD
  U[Navegador] -->|HTTPS| W
  subgraph Lightsail Linux
  W[Caddy] --> A[FastAPI]
  A --> D[(PostgreSQL)]
  end
~~~

El equipo cotizó 1 GB en Virginia del Norte por USD 6.862 al mes para 730 horas. IaaS permite controlar Linux y obtener una demo sencilla. La VM concentra el riesgo de falla. El presupuesto de aviso de 5 USD queda por debajo de la referencia histórica.

## F2 · medición

~~~mermaid
flowchart TD
  C[20 lectores] --> T[Tickets]
  R[100 resoluciones] --> T
  R --> N[Bandeja de cada dueño]
  C --> M[JSON con tiempos]
  N --> M
~~~

El acuerdo de laboratorio no implica compensación contractual. Se miden tiempos desde el cliente. El muestreo cada medio segundo puede retrasar la observación aun cuando el aviso ya esté persistido.

## F3 · partición y replicación

~~~mermaid
flowchart TD
  D[(Primario)] --> H[Historial por hash de folio]
  H --> H0[h0]
  H --> H1[h1]
  D -->|WAL asíncrono| R[(Secundario de lectura)]
~~~

El folio conserva juntos los cambios de un caso. Una igualdad permite podar particiones. Los reportes globales deben recorrer ambas. La partición no añade servidores. Replicar consume E/S, permite verificar una copia y admite retraso. No existe conmutación automática de escritura. Las sumas MD5 detectan diferencias accidentales en el banco. No ofrecen autenticidad criptográfica.

## F4 · Docker y balanceo

~~~mermaid
flowchart TD
  B[Cliente local] --> W[Caddy con frontend]
  W --> T1[tickets]
  W --> T2[alternate]
  W --> A[auth]
  W --> N[notifications]
  T1 & T2 & A & N --> D[(db y volumen)]
  P[Prometheus] --> T1 & T2 & A & N
~~~

Caddy alterna dos destinos y sondea salud cada dos segundos. No depende de afinidad. Las sesiones opacas se validan por su digest en la misma base. Compose usa dos nombres fijos. El escalado dinámico corresponde al Service y al HPA de Kubernetes.

## F5 · frontera de confianza

~~~mermaid
flowchart TD
  B[Navegador] -->|Loopback o TLS| W[Caddy]
  W -->|backend| A[API con rol SQL por función]
  A -->|storage| D[(PostgreSQL)]
  M[Migración puntual] --> D
~~~

El registro jamás acepta un rol. La clave se deriva con scrypt y sal aleatoria. El token aleatorio dura ocho horas y se revoca al salir. Se valida el propietario o responsable en el servidor. Suspender a un agente revoca sus sesiones. La red interna sin TLS y las cuentas de demo con clave compartida son límites de laboratorio. Antes de publicar se requieren claves por usuario, límites de intentos, cifrado de disco y tráfico interno, copias verificadas y rotación de secretos. El laboratorio no acredita todavía AWS IAM ni un CNI con aislamiento efectivo.

## F6 · creación y contrato de microservicios

~~~mermaid
sequenceDiagram
  participant U as Solicitante
  participant A as Auth
  participant T as Tickets
  participant D as PostgreSQL
  U->>A: Iniciar sesión
  A->>D: Guardar digest y vencimiento
  A-->>U: Token
  U->>T: POST cases con token
  T->>D: Validar sesión y rol
  T->>D: Insertar ticket e historial en una transacción
  D-->>T: Confirmación
  T-->>U: 201 con folio
~~~

Se utiliza JavaScript sin compilación para reducir dependencias y SQL versionado con psycopg para exponer particiones, permisos y bloqueos de forma explícita. Cada servicio es un proceso desplegable. Comparten un contrato SQL para sesiones y eventos. Es más fácil mantener atomicidad, pero evolucionar el esquema requiere coordinación. Se eligió asignación previa obligatoria para que los agentes solo vean sus casos. La bandeja recibe la resolución. El resto de los cambios se consulta en el historial.

## F7 · avisos y topología Kind

~~~mermaid
sequenceDiagram
  participant T as Tickets
  participant D as PostgreSQL
  participant N as Notificaciones
  participant U as Dueño
  T->>D: Bloquear caso, resolver, insertar historial y outbox
  D-->>T: Commit
  N->>D: Reclamar lote con SKIP LOCKED
  N->>D: Marcar procesado e insertar aviso en una transacción
  U->>N: Leer bandeja
  N-->>U: Avisos propios
~~~

Si el consumidor se detiene, el evento sigue pendiente. Ante fallo de transacción ambas escrituras se revierten. Se reintenta tras un segundo de error. La clave única por folio es válida porque no se permite reabrir casos.

~~~mermaid
flowchart TD
  L[Port forward] --> W[Service web y Caddy]
  W --> A[Auth]
  W --> S[Service tickets]
  W --> N[Notificaciones]
  H[HPA con Metrics Server] --> T[2 a 5 Pods]
  S --> T
  T & A & N --> D[(PostgreSQL con PVC)]
  P[Prometheus por DNS] --> T & A & N
~~~

## AWS · propuesta sin aprovisionar

Para una demo de un nodo se propone Linux Lightsail 4 vCPU, 16 GB y SSD 320 GB con K3s, USD 84 por mes según [tarifa pública Linux IPv4](https://aws.amazon.com/lightsail/pricing/). Dos nodos iguales costarían aritméticamente USD 168 antes de discos adicionales, balanceador, DNS, snapshots, impuestos y transferencias. No equivalen a control plane de alta disponibilidad. Para producción cotizar EKS y RDS Multi-AZ por separado. Sin gasto verificado ni créditos asumidos. Verifica vigencia, elegibilidad y saldo antes de iniciar. No se generó una nueva exportación de calculadora.

Publicar solo HTTPS con dominio y certificado válido. Restringir SSH a administración autorizada. Mantener datos y plano de control privados, usar respaldo externo cifrado y separar la identidad de despliegue de las de ejecución. Para AWS Budgets, abrir Billing and Cost Management, Budgets, crear presupuesto mensual de costo de USD 5, añadir alertas reales al 80 y 100 % y pronóstico al 100 %. Configurar destinatario, revisar el estado y confirmar la suscripción si se usa SNS. Conservar captura con destinatario oculto y comprobar recepción sin inducir gasto. Un aviso no corta el servicio. [Guía de presupuestos](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-create.html).
