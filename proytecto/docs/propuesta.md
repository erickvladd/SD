# Mesa de ayuda con tickets y notificaciones

**Propuesta de proyecto · Equipo 5 · Sistemas Distribuidos · ESCOM-IPN · Grupo 7CV1**

## Problema

Cuando una persona reporta una falla de laboratorio por chat o de palabra, es difícil saber quién la está atendiendo y cuándo se resolvió. Si dos personas preguntan por el mismo incidente, el personal puede duplicar trabajo. Proponemos una mesa de ayuda para concentrar los reportes, dar un folio a cada solicitud y conservar su historial hasta el cierre.

## Usuarios

El solicitante, ya sea estudiante o docente, registra el incidente, consulta sus propios tickets y recibe avisos sobre su avance. El agente de soporte revisa la cola, asume un caso y documenta la solución. Un coordinador distribuye los casos entre agentes y consulta los pendientes. Para las pruebas utilizaremos cuentas y reportes ficticios.

## Alcance del primer prototipo

El solicitante captura título, descripción y ubicación del problema. El sistema devuelve un folio y deja el ticket abierto. Un agente lo toma, cambia su estado a «En atención» y registra el resultado para marcarlo como «Resuelto». Cada transición conserva fecha, responsable y estado anterior. El solicitante recibe una notificación dentro de la aplicación y puede consultar el historial. El correo y los adjuntos quedan como ampliaciones posteriores.

## Cómo comprobaremos que funciona

Durante la demostración, un estudiante reportará una computadora sin conexión. Un agente localizará el folio, tomará el caso y registrará la solución. Al volver a consultar el ticket, el estudiante deberá ver la resolución y su aviso. Una segunda cuenta de estudiante solo podrá consultar sus propios casos. Después mediremos el tiempo de consulta bajo carga y comprobaremos que los tickets persistidos siguen disponibles tras reiniciar el servicio.

## Evolución prevista

Comenzaremos con una API de tickets y almacenamiento persistente. Separaremos el procesamiento de avisos para poder reintentarlos si el servicio de notificaciones se interrumpe. Las fases posteriores incorporarán partición y réplica de datos, balanceo, autoescalado y controles de seguridad. La demostración final se realizará sobre Kubernetes.
