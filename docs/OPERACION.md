Primer corte DEMO limpio: usar FIRST_DEPLOY_DEMO.md y first_deploy_demo.sh.
Este documento describe las actualizaciones posteriores y adopción revisada.

# Operación

1. PC: preparar desde el SHA develop esperado; validar runtime/build/smoke.
2. Revisar y autorizar commit/push del repositorio deploy.
3. Servidor, en ventana aprobada: git pull --ff-only.
4. Configurar .env privado o CORRESPONDENCIA_ENV_FILE; confirmar volúmenes,
   PostgreSQL 16, storage 10001:10001, disco y subnet.
5. preflight.sh valida Docker, Compose y volúmenes sin crearlos.
6. deploy.sh: build -> detener app -> backup -> current/heads/plan.
7. Si hay pendientes, solo --migrate autoriza upgrade head.
8. up -d --no-deps --wait backend web -> healthcheck.

El servidor construye backend Python y Apache con build Flutter precompilado.
No necesita Flutter, fuentes Dart, tests de desarrollo ni herramientas frontend.
Las imágenes base públicas pueden descargarse al construir; no existe acceso a
imágenes privadas, registro de releases ni plataforma de imagen publicada.

No ejecutar docker compose down -v ni eliminar volúmenes. No usar stamp,
downgrade o reconciliación automática. No recrear PostgreSQL para actualizar app.
Si Alembic current falla, conservar el diagnóstico sanitizado y respaldo, detener
y diseñar reconciliación. Base sin revisión pero con tablas también se rechaza.

La consulta pública comparte /api y nunca debe cachearse con datos autenticados.
COOKIE_SECURE=true requiere HTTPS externo; el smoke HTTP local comprueba headers,
y login/refresh/logout con un usuario sintético; no sustituye un login de navegador con cookie Secure. Validar HTTPS real en otra fase.
## Actualización de aislamiento de sesiones

La actualización conserva la revisión Alembic vigente. Primero actualice el
deployment de Correspondencia y luego el de RRHH. Publique los builds web que
se sirven por separado después de que ambas API pasen sus healthchecks.

Las sesiones web nuevas usan una cookie HttpOnly con una ruta por pestaña.
La primera apertura con el nuevo build pide iniciar sesión. Los clientes con
el protocolo anterior mantienen sus rutas de autenticación durante el cambio.
