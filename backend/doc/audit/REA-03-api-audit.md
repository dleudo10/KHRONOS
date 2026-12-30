# REA-03 · Auditoría de la API
 
**Commit:** `a6d721a` · **Fecha:** 2026-12-29 · **Base:** `/api/v1/`
 
## 1. Condiciones de la prueba
 
Se ejecutó sobre una copia local con `APIClient` de DRF, **SQLite vacío y un OLIMPO simulado**. Falta repetir contra OLIMPO real y SQL Server.
 
Formato de respuesta:
```json
{ "success": true, "message": "…", "data": {}, "errors": null }
```
En algunos errores de validación `message` llega como lista y no como texto.
 
## 2. Autenticación
 
| Caso | Resultado |
|---|---|
| Sin token | 401 ✅ |
| Token inválido | 401 ✅ |
| Sin permiso al listar | 403 ✅ |
 
## 3. Interventores
 
| Método y ruta | Caso | Resultado | Error | Corrección |
|---|---|---|---|---|
| GET `intervenors/` | Lista, búsqueda, filtro, orden | 200 ✅ | — | — |
| POST `intervenors/` | Válido | 201 ✅ | — | — |
| POST `intervenors/` | Código repetido en minúsculas | 400 ✅ | — | — |
| POST `intervenors/` | Código repetido en mayúsculas | **500** ❌ | IntegrityError | C-1 |
| GET `intervenors/{id}/` | Existe / no existe | 200 / 404 ✅ | — | — |
| PUT, PATCH `intervenors/{id}/` | Editar | 200 ✅ | — | — |
| DELETE `intervenors/{id}/` | **Usuario sin permisos**, sin miembros | **204, borra** ❌ | Seguridad | C-2 |
| DELETE `intervenors/{id}/` | Con miembros | **500** ❌ | ProtectedError | C-2 |
| GET `intervenors/summary/` | — | 200 ✅ | — | — |
| PATCH `intervenors/{id}/status/` | `false` booleano | 200 ✅ | — | — |
| PATCH `…/status/` | `"false"` texto | **200, lo activa** ❌ | `bool("false")` es verdadero | C-3 |
| PATCH `…/status/` | Cuerpo vacío | 200, alterna | No es idempotente | C-3 |
| GET `…/memberships/` | Con usuario inexistente | 200 ⚠️ | `user: null` | Validar al agregar |
| POST `…/add_member/` | Sin `is_leader` | **500** ❌ | KeyError | C-4 |
| POST `…/add_member/` | Líder nuevo, segundo líder, reingreso | 200 ✅ | — | — |
| POST `…/add_member/` | Miembro repetido | 400 ✅ | — | — |
| POST `…/add_member/` | Usuario inexistente | 200 ⚠️ | No se valida | Consultar OLIMPO |
| POST `…/add_member/` | Interventor inactivo | 200 ⚠️ | No se valida | Rechazar |
| POST `…/handle_leader/` | Válido | 200 ✅ | — | — |
| POST `…/handle_leader/` | `membership_id: null` | 400 | El tipo del frontend permite `null` | Ajustar el tipo |
| POST `…/remove_member/` | Primera / segunda vez | 200 / 404 ✅ | — | — |
 
## 4. Workflows
 
| Método y ruta | Caso | Resultado | Error | Corrección |
|---|---|---|---|---|
| GET `workflows/`, `workflows/{id}/` | — | 200 ✅ | — | — |
| POST `workflows/` | Completo | 201 ✅ | `version_number` devuelve el **ID** de la versión | Renombrar a `version_id` (y en el frontend) |
| POST `workflows/` | Sin `description` | **500** ❌ | KeyError | C-5 |
| POST `workflows/` | Sin `is_active` | **500** ❌ | KeyError | C-5 |
| POST `workflows/` | Código repetido | 400 ✅ | — | — |
| PATCH `workflows/{id}/` | — | 200 ✅ | — | — |
| PUT `workflows/{id}/` | No probado | — | — | — |
| DELETE `workflows/{id}/` | Usuario sin permisos | **500** ❌ | ProtectedError; la ruta está abierta | C-2 |
| GET `workflows/summary/` | — | 200 ✅ | — | — |
| PATCH `workflows/{id}/status/` | — | 200 ✅ | — | — |
| GET `workflows/{id}/details/` | Existe / no existe | 200 / 404 ✅ | — | — |
| GET `workflows/{id}/details/` | Usuario sin permisos | **200** ❌ | Falta permiso | C-6 |
| POST `workflows/{id}/versions/` | Cualquier caso | **400 siempre** ❌ | "version_number es requerido" | C-7 |
 
## 5. Otras rutas
 
| Ruta | Resultado |
|---|---|
| `/api/schema/`, `/api/docs/` | 200 sin autenticación. Restringir en producción. |
| `/api/redoc/` | No probado. |
 
El esquema OpenAPI no describe la autenticación Bearer (falta un `OpenApiAuthenticationExtension`).
 
## 6. Dependencias de OLIMPO
 
| Endpoint | Quién lo llama | Se espera |
|---|---|---|
| `GET /api/v1/apps/me/` | Backend | `sub`, `external_id`, `application`, `permissions` |
| `GET /api/v1/application-users/` | Backend (por `external_id`) y frontend (candidatos) | `data.results[]` |
 
**Por verificar:** si OLIMPO pagina este listado, el backend solo lee la primera página y algunos miembros saldrían sin perfil.
 
## 7. Endpoints que faltan
 
- Guardar borrador (nodos y transiciones).
- Validar y publicar una versión; archivarla.
- Altas, instancias y tareas (tomar, iniciar, completar, cancelar).
- Tablero de camas, notificaciones y métricas.
 
## 8. Correcciones
 
C-1 a C-7 se probaron en la copia local.
 
**C-1** · `intervenor_serializer.py`: reemplazar `validate_code` para normalizar antes de validar.
```python
def to_internal_value(self, data):
    code = data.get("code")
    if isinstance(code, str):
        data = {**data, "code": code.strip().lower()}
    return super().to_internal_value(data)
```
 
**C-2** · `core/views/soft_delete.py`: quitar `mixins.DestroyModelMixin,` de `SoftDeleteViewSet` (queda 405; para dar de baja ya existe `status`).
 
**C-3** · mismo archivo (requiere `from rest_framework import serializers`):
```python
if "is_active" not in request.data:
    raise serializers.ValidationError({"is_active": "Este campo es requerido."})
new_state = serializers.BooleanField().run_validation(request.data["is_active"])
```
 
**C-4** · `intervenor_view.py`, `add_member`:
```python
is_leader=serializer.validated_data.get("is_leader", False),
```
 
**C-5** · `workflow_view.py`, `create`:
```python
description=data.get("description", ""),
is_active=data.get("is_active", True),
```
 
**C-6** · `workflow_view.py`, `permission_map`:
```python
"details": "workflows.view_workflow",
```
 
**C-7** · `workflow_version_save_serializer.py`, dentro de `Meta`:
```python
read_only_fields = ["version_number", "status", "created_at"]
```
Con esto queda un caso: un workflow inexistente en `versions` responde 500. Usar `get_object_or_404(Workflow, pk=pk)` antes de crear.
 