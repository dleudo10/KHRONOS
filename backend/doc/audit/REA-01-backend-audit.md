# REA-01 · Auditoría del backend
 
**Repositorio:** dleudo10/KHRONOS · **Commit:** `a6d721a` · **Fecha:** 2026-12-29
Los identificadores `H-xx` se detallan en [REA-05](REA-05-technical-debt.md).
 
## 1. Resumen
 
El backend tiene dos módulos con API (interventores y workflows) sobre una base común reutilizable. La parte operativa (alta, instancias, tareas, eventos, notificaciones) no existe todavía. No hay pruebas automatizadas ni procesos asíncronos.
 
Stack: Django 6.1, DRF 3.18, django-simple-history, drf-spectacular, mssql-django.
 
## 2. Arquitectura
 
```
backend/
├── config/            settings (base, development, production), urls, wsgi, asgi
├── apps/
│   ├── core/          autenticación OLIMPO, permisos, ViewSets base, historial, paginación
│   ├── intervenors/   models + api/v1 (views, serializers, repositories) + cliente de directorio
│   ├── workflows/     models + api/v1 (views, serializers, repositories)
│   ├── operations/    solo WorkflowInstance (app no instalada)
│   ├── external_data/ esqueleto
│   ├── task/          esqueleto
│   └── notifications/ esqueleto
└── utils/             get_bearer_token
```
 
Flujo de una petición: `ViewSet → Serializer → Repository → Model`. La respuesta se envuelve en `{success, message, data, errors}` (`core/mixin.py`).
 
## 3. Inventario de aplicaciones
 
| Aplicación | Responsabilidad | Estado | En `INSTALLED_APPS` | Observaciones |
|---|---|---|---|---|
| core | Funcionalidad compartida | Parcial | Sí | Modelo base con historial, ViewSets, paginación (7 por página, máx. 30), permisos y autenticación contra OLIMPO con caché de 30 s. Los permisos permiten por defecto lo no declarado (H-06). |
| intervenors | Interventores y sus miembros | Parcial | Sí | CRUD, resumen, estado, miembros y líder. Errores 500 en casos comunes (H-07). |
| workflows | Definición de procesos | Parcial | Sí | Crear, listar, editar, detalle y resumen. Crear versión siempre falla (H-02). No se pueden guardar nodos ni transiciones, ni publicar (H-05). |
| external_data | Datos del alta del paciente | Pendiente | No | `PatientDischarge` está vacío. No hay consulta a la BD de altas. |
| operations | Ejecución de procesos | Pendiente | No | Solo `WorkflowInstance`, sin migración. Conviven `models.py` y `models/`. `task_intance.py` está vacío y mal escrito. |
| task | Eventos de tareas | Pendiente | No | `TaskEvent` está vacío. |
| notifications | Avisos a usuarios | Pendiente | No | Sin modelos ni vistas. |
 
Las cuatro apps no instaladas declaran `name` sin el prefijo `apps.`; hay que corregirlo antes de instalarlas.
 
**Sugerencia:** `TaskInstance` y `TaskEvent` en una sola app (`operations`). Se escriben en la misma transacción y separar `task` no aporta.
 
## 4. Inventario de modelos
 
"Coincide" compara contra el MER. El detalle está en [REA-04](REA-04-database-audit.md).
 
| Modelo | App | Coincide | Observaciones |
|---|---|---|---|
| Intervenor | intervenors | Sí, con extras | Atributos completos (`updated_at`; en el MER figura `update_at`). Extra: tabla histórica. |
| IntervenorMembership | intervenors | **Parcial** | El MER dice `user_id bigint`; el código usa `user varchar(128)` con el `external_id` de OLIMPO. Extra: un solo líder activo por equipo. |
| Workflow | workflows | Parcial | Extra: `created_at`, `updated_at`. Índices redundantes en `code` e `is_active`. |
| WorkflowVersion | workflows | Parcial | Extra: `created_at`, `published`, `updated_at` y restricción de una sola publicada. Conviene llevarlos al MER. |
| WorkflowNode | workflows | Sí, con diferencias menores | `sla_minutes`, duración e interventor admiten nulo; `configuration` es JSON. |
| WorkflowTransition | workflows | **Parcial** | Falta la unicidad (versión, origen, destino) del MER. |
| WorkflowInstance | operations | No | Falta la FK a `PatientDischarge`; `created_at` no se llena solo. |
| PatientDischarge | external_data | No | Clase vacía. |
| TaskInstance | operations | No | No existe. |
| TaskEvent | task | No | Clase vacía. |
| Notification | notifications | No | No existe. |
 
## 5. Inventario de serializers
 
### Interventores
 
| Serializer | Modelo | Responsabilidad | Validaciones |
|---|---|---|---|
| IntervenorSerializer | Intervenor | Crear, editar y ver un interventor | `name` máx. 200; `code` slug único máx. 20, se guarda en minúsculas. La unicidad se valida **antes** de pasar a minúsculas (H-07). |
| InterventorListSerializer | Intervenor | Listado con líder y totales (solo lectura) | Ninguna. `pending`, `average`, `sla` y `compliance` son valores fijos. |
| IntervenorSummarySerializer | — | KPIs: total, activos, usuarios, sin líder | Solo salida. |
| IntervenorMembershipsSerializer | — (dict) | Listar miembros con su perfil | Solo salida. |
| OlimpoUserSerializer | — | Perfil anidado de OLIMPO | Solo salida. |
| CreateIntervenorMembershipSerializer | IntervenorMembership | **Asociar un usuario** a un interventor (no crea interventores) | `user` obligatorio, máx. 128; rechaza si ya es miembro activo. No valida que el usuario exista ni que el equipo esté activo (H-17). |
| HandleLeaderSerializer | — | Nombrar o quitar líder | `membership_id` ≥ 1, `is_leader` booleano. |
| RemoveMemberSerializer | — | Retirar un miembro | `membership_id` ≥ 1. |
 
### Workflows
 
| Serializer | Modelo | Responsabilidad | Validaciones |
|---|---|---|---|
| WorkflowSaveSerializer | Workflow | Crear y editar | `name` y `code` obligatorios; `code` único. `description` e `is_active` opcionales, pero la vista los exige (H-07). |
| WorkflowSerializer | — | Listado y consulta con datos de la última versión | Solo salida. |
| WorkflowDetailsSerializer | Workflow | Detalle con versiones y resumen | Solo salida. |
| WorkflowVersionDetailSerializer | WorkflowVersion | Versión con nodos, transiciones y conteos | Solo salida. |
| WorkflowNodeDetailSerializer | WorkflowNode | Nodo | Solo salida. |
| WorkflowTransitionDetailSerializer | WorkflowTransition | Transición con nombres de nodos | Solo salida. |
| WorkflowSummarySerializer | — | Versión publicada, nodos y 3 actividades recientes | Solo salida. |
| WorkflowSummaryKpisSerializer | — | KPIs globales | Solo salida. |
| WorkflowVersionSaveSerializer | WorkflowVersion | Crear versión borrador | Impide dos borradores, pero exige `version_number` y por eso siempre falla (H-02). |
 
## 6. Vistas y repositorios
 
| Componente | Acciones |
|---|---|
| IntervenorViewSet | CRUD, `status`, `summary`, `memberships`, `add_member`, `handle_leader`, `remove_member` |
| WorkflowViewSet | CRUD, `status`, `summary`, `details`, `versions` |
| IntervenorRepository | Listado anotado, resumen, miembros, agregar, líder y retirar (transaccionales) |
| WorkflowRepository | Crear con nodos inicio/fin, listar, detalle, nueva versión, resumen. `save_draft` está sin terminar. |
 
## 7. Seguridad y permisos
 
**Lo que está bien**
- Token Bearer validado contra `/apps/me/` de OLIMPO y verificación de `application == "khronos"`.
- En caché se guarda el hash del token, no el token.
- La sesión HTTP compartida no guarda cookies.
- Permisos declarados por acción.
 
**Lo que hay que corregir**
- `DELETE` está expuesto sin permiso: cualquier usuario autenticado puede borrar (H-01).
- `details` de workflows no exige permiso (H-06).
- Un permiso revocado sigue vigente hasta 30 s (aceptable, dejarlo documentado).
- `APPLICATION_ADMIN_ROLE_CODE` está definido y no se usa.
- Las URL de OLIMPO apuntan a `127.0.0.1` (H-13).
 
Permisos que OLIMPO debe entregar:
`intervenors.view_intervenor`, `.create_intervenor`, `.change_intervenor`, `.view_metrics`, `.manage_members`;
`workflows.view_workflow`, `.create_workflow`, `.change_workflow`, `.view_metrics`, `.create_workflow_versions`.
 
## 8. Procesos asíncronos
 
No hay ninguno: ni Celery, ni Redis, ni comandos programados.
 
Para la consulta de altas cada minuto:
- **Opción simple:** un comando `manage.py sync_discharges` lanzado por el programador de tareas del servidor.
- **Opción con Celery beat + Redis:** útil si además habrá vigilancia de SLA y notificaciones en segundo plano.
 
En ambos casos se necesita:
1. Unicidad por `(clinic_id, source, source_reference)` con `source_reference` obligatorio.
2. Guardar la marca de la última lectura y releer un margen (por ejemplo, 10 minutos) para no perder altas registradas tarde.
3. Impedir dos ejecuciones simultáneas.
4. Usuario de solo lectura en la BD de origen, con tiempo límite de consulta.
5. Registrar cada corrida: cuántas altas leyó, creó y falló.
6. Definir qué pasa si el alta se anula en el sistema de origen.
 
## 9. Faltantes y riesgos
 
| Faltante | Riesgo si no se resuelve |
|---|---|
| Integración de altas | No hay dato de inicio: no se puede medir nada. |
| Motor de instancias y tareas | El producto no cumple su objetivo. |
| Guardar y publicar el grafo, con validación en el servidor | No se puede configurar ningún flujo. |
| Relación servicio → workflow | No se sabe qué flujo aplicar a cada alta (H-10). |
| Pruebas automatizadas | Las regresiones pasan sin verse (H-14). |
 