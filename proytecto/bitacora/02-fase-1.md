# Fase 1 · Decisiones de arquitectura

**Equipo 5 · Proyecto Mesa de Ayuda**

Preparamos el diseño inicial del recorrido de alta, atención y resolución de tickets. Propusimos avisos persistentes dentro de la aplicación para que el solicitante pueda consultarlos al volver a entrar.

| Decisión | Motivo |
|---|---|
| AWS Lightsail para el piloto | El equipo ya dispone de una estimación reproducible y de un presupuesto de seguimiento. |
| Servir interfaz, API y base desde una instancia | Permite probar el flujo funcional con un solo paquete. Aceptamos la dependencia de un solo servidor durante el piloto. |
| Registrar resolución y aviso en una transacción | Evita que el ticket quede resuelto sin un aviso asociado. |

**Costo de referencia:** USD 6.86 al mes antes de descuentos. Esta fase documenta el diseño y la cotización. El despliegue y las mediciones quedan para la implementación.

**Próximo acuerdo del equipo:** definir en F2 el indicador, objetivo, ventana y método de medición de cada SLO.

[Arquitectura y diagrama](../docs/F1-arquitectura.md)
