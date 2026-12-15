# Integración manual en proytecto

Solo después de revisar el proyecto y con permiso de escritura del equipo. No se realizó ninguna operación de escritura en el repositorio compartido. Usa dos clones hermanos y una rama nueva. Desde la raíz de SD comprueba que el árbol esté limpio y parte de la rama base acordada.

~~~powershell
git status --short
git switch -c feature/mesa-laboratorios
$src = Resolve-Path ../mesa-ayuda-sistemas-distribuidos
$dst = Resolve-Path ./proytecto
$files = git -C $src ls-files
foreach ($rel in $files) {
  $to = Join-Path $dst $rel
  if (Test-Path $to) { Write-Warning "Conservar y comparar manualmente $rel"; continue }
  New-Item -ItemType Directory -Force -Path (Split-Path $to) | Out-Null
  Copy-Item -LiteralPath (Join-Path $src $rel) -Destination $to
}
Set-Location proytecto
py -3.12 setup.py
docker compose config --quiet
docker compose up -d --build
~~~

La lista de Git incluye frontend, services, database, infra, tests, docs, bitacora y archivos de configuración. Nunca copies .git, .env, volúmenes ni entornos Python. Conserva README.md, docs/propuesta.md y su PDF, docs/F1-arquitectura.md, docs/F2-sla-slo.md, costos y toda la bitácora original. Para el README en conflicto copia el nuevo con nombre IMPLEMENTACION.md en proytecto y enlázalo desde el original. Revisa posibles conflictos en .gitignore, Dockerfile, compose.yaml y scripts antes de iniciar. Asegura que .env se ignore. La configuración y builds se resuelven desde proytecto. Detén la otra copia antes de reutilizar puertos.

Ejecuta las pruebas de PRUEBAS.md y revisa cada diferencia antes de proponer cambios. Desde proytecto, una vez autorizada la integración futura:

~~~powershell
git check-ignore .env
git add -- .
git diff --cached --stat
git diff --cached --name-only
~~~

Si hay secretos o cambios al material histórico, retíralos del índice antes de continuar. Cuando el equipo apruebe el contenido, crea el commit con tu identidad, publica la rama y usa Compare & pull request hacia la base acordada. Incluye pruebas, límites y atribución de IA. No hagas push directo a la rama base.

~~~powershell
git commit -m "Integrar mesa de ayuda en proytecto"
git push -u origin feature/mesa-laboratorios
~~~
