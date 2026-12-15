Proyecto independiente. F1 conserva Lightsail como referencia. F2 exige medición desde el cliente. F3–F7 separan servicios con PostgreSQL compartido, Caddy y Kind. Sin cambios al equipo.

## 14 de diciembre de 2026 · sesión de desarrollo

1. Se revisaron convocatoria, propuesta, F1, F2 y arranque. Se creó un árbol independiente dentro de una ruta anidada de ensayo.
2. Se probaron migraciones y APIs en PostgreSQL 16.2. Se agruparon los procesos en un solo banco por aislamiento de red del entorno.
3. Se registró la corrida larga de F2 en desarrollo local. Se separaron sondeos y lecturas. El mismo equipo alojó generador y servicios.
4. Se conectaron las tres vistas y se sustituyó un ejecutable Chromium ausente por otro compatible para probar el navegador.
5. Se validaron HTTPS, reparto, pérdida de un proceso, evento pendiente, recuperación, reinicio y copia física. Se sustituyó la cuenta administrativa de copia por un rol de replicación.
6. Se validó el modelo Compose v2.39.4 y el esquema de 23 recursos Kubernetes 1.32. Sin motor Docker, no se observaron Pods ni arranques de imágenes.
7. Se publicó el desarrollo en un repositorio privado independiente. Las entregas históricas del equipo no se reconstruyeron. Codex generó código, pruebas y documentación a partir de la solicitud. Los commits publicados mediante la cuenta conectada no prueban autoría individual del equipo.
