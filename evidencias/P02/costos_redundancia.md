# Costos de referencia y límites de la cotización — P02

Fuente: `proytecto/docs/costos/P1-Mesa-de-Ayuda.csv`, AWS Pricing Calculator, exportado 22/11/2026. **Moneda USD; estimación, no factura real.**

| Elemento | Cantidad | USD/mes | Estado |
|---|---:|---:|---|
| Lightsail 1 GiB, 730 h, `us-east-1` | 1 | **6.862** | Única cotización sustentada |
| Hipótesis: duplicar solo el mismo paquete, 730 h cada uno | 2 | **13.724** | Piso aritmético; **no equivale a alta disponibilidad garantizada** |
| Diferencia aritmética de duplicar paquete | +1 | **+6.862** | No incluye balanceador, datos ni tráfico |
| AWS EC2 (dos AZ) | 2 VM | **Pendiente** | Cotizar clase/horas/disco |
| Application Load Balancer Multi-AZ | 1 | **Pendiente** | Horas + LCU |
| RDS Single / Multi-AZ PostgreSQL | 1 DB | **Pendiente** | Clase, disco, IOPS, backups |
| S3 Standard | 1 bucket | **Pendiente** | GB almacenados, solicitudes, transferencia |
| DNS, transferencia y monitor | — | **Pendiente** | Según consumo y arquitectura |

**Fórmula de comparación reproducible:**

`Costo reforzado = 2×EC2_mes + ALB_mes + RDS_MultiAZ_mes + S3_mes + transferencia_mes + monitor_mes`.

`Costo extra = Costo reforzado − 6.862 USD/mes` (comparación preliminar con la solución monolítica; distinta arquitectura y nivel de servicio).

No se inventan precios de servicios gestionados ausentes en F1. Para obtener los valores faltantes se necesita una nueva exportación de AWS Pricing Calculator con la **misma región `us-east-1`, mes de 730 h y supuestos definidos**. Una nota para entrega máxima: la pregunta de Google Cloud México requiere otra cotización específica si se pretende comparar esa arquitectura.
