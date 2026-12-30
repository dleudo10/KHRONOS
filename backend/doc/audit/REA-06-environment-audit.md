# REA-06 · Ambiente, base de datos y despliegue
 
**Commit:** `a6d721a` · **Fecha:** 2026-12-29
 
## 1. Estado
 
| Tema | Hoy |
|---|---|
| Ambientes | `development` y `production`. No hay ambiente de pruebas. |
| BD | SQLite en ambos; SQL Server solo configurado como `clinica`. |
| Logs | Solo en producción, archivo diario, 30 días, y solo de `django.*`. |
| Backups | No existen. |
| Despliegue | Sin scripts, contenedores, CI ni servidor de aplicación. |
 
## 2. Requisitos
 
- Python 3.12 o superior.
- Node 22.12 o superior.
- ODBC Driver 17 for SQL Server. **Sin las librerías ODBC ni siquiera arranca `manage.py check`.**
- OLIMPO accesible (desarrollo: puerto 8000).
 
Puertos: OLIMPO 8000, backend 8004, frontend 5175.
 
## 3. Variables
 
`backend/.env` (no hay plantilla en el repo; crear `.env.example`):
 
```dotenv
SECRET_KEY=cambiar
DB_NAME=
DB_USER=
DB_PASSWORD=
DB_HOST=
DB_PORT=1433
# opcionales
OLIMPO_APP_CONTEXT_URL=http://127.0.0.1:8000/api/v1/apps/me/
APPLICATION_ADMIN_ROLE_CODE=khronos_admin
```
 
Las `DB_*` son obligatorias aunque no se usen. `OLIMPO_USERS_LOOKUP_URL` está fija en el código; cambiarla a:
```python
OLIMPO_USERS_LOOKUP_URL = env("OLIMPO_USERS_LOOKUP_URL", default="http://127.0.0.1:8000/api/v1/application-users/")
```
 
`frontend/.env`: `VITE_API_URL`, `VITE_OLIMPO_API_URL`, `VITE_OIDC_AUTHORITY`, `VITE_OIDC_CLIENT_ID`, `VITE_OIDC_REDIRECT_URI`, `VITE_OIDC_POST_LOGOUT_REDIRECT_URI`, `VITE_OIDC_SCOPE`.
Se incrustan al compilar: nunca poner secretos.
 
## 4. Instalación en desarrollo (Windows PowerShell)
 
Antes: agregar `drf-spectacular==0.30.0` a `requirements.txt` (H-04).
 
```powershell
git clone https://github.com/dleudo10/KHRONOS.git
cd KHRONOS\backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
# crear .env
python manage.py migrate
python manage.py check
python manage.py runserver 8004
```
```powershell
cd KHRONOS\frontend
npm ci
# crear .env
npm run dev   # http://localhost:5175/khronos/
```
 
En OLIMPO: registrar la aplicación `khronos`, el cliente OIDC con los redirect URI, los permisos (REA-01, sección 7) y permitir CORS desde el frontend.
 
## 5. Migraciones
 
1. `python manage.py makemigrations --check --dry-run`
2. Revisar el SQL: `python manage.py sqlmigrate <app> <número>`
3. Backup.
4. `python manage.py migrate`
 
No borrar ni editar migraciones ya aplicadas. Antes de producción, ensayar todas sobre SQL Server vacío.
 
## 6. Ambiente de pruebas (propuesta)
 
- `config/settings/test.py` con `default` en SQL Server de pruebas (o SQLite para pruebas rápidas) y sin conexión real a `clinica`.
- OLIMPO simulado en las pruebas.
- Datos sintéticos; **nunca datos reales de pacientes**.
- En cada cambio: `python manage.py test`, `npm run build`, `npm run lint`.
 
## 7. Pendientes de producción
 
`check --deploy` avisa, entre otras cosas, de la falta de HSTS, redirección a HTTPS y cookies seguras. Lo principal:
 
- BD propia en SQL Server (no SQLite).
- `STATIC_ROOT` (hoy `collectstatic` falla).
- HTTPS, cookies seguras y redirección.
- `ALLOWED_HOSTS` y CORS desde variables (hoy `10.0.0.3` fijo).
- Servidor WSGI y proxy (según el sistema operativo del servidor).
- Servir el frontend bajo `/khronos/` con redirección de rutas a `index.html`.
- Caché compartida (Redis) si hay varios procesos.
- Restringir `/api/docs/` y `/api/schema/`.
- Loggers para `apps.*` y la sincronización de altas.
 
## 8. Despliegue (propuesta, sin probar)
 
1. Backup de BD y de la versión actual.
2. Obtener la etiqueta a desplegar.
3. `pip install -r requirements.txt`
4. `python manage.py migrate --settings=config.settings.production`
5. `python manage.py collectstatic --noinput --settings=config.settings.production`
6. `npm ci && npm run build`; publicar `dist/`.
7. Reiniciar servicios.
8. Verificar: inicio de sesión, lista de interventores, lista de workflows y logs.
9. Si falla: volver a la etiqueta anterior y restaurar el backup si hubo migraciones.
 
## 9. Backups (propuesta)
 
Completo diario, log de transacciones cada 15 a 60 minutos, copia fuera del servidor, retención de 30 días y restauración de prueba mensual. Acordar estos valores con TI.
 
## 10. Para cerrar la tarea
 
Falta confirmar: sistema operativo y servidor de destino, motor de la BD propia, quién administra backups, y repetir la sección 4 en un equipo limpio contra OLIMPO real.
 