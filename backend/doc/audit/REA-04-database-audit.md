# REA-04 · Auditoría de base de datos contra el MER
 
**Commit:** `a6d721a` · **Fecha:** 2026-12-29
 
## 1. Estado real
 
- `makemigrations --check`: sin cambios pendientes en las apps instaladas.
- La BD de desarrollo es SQLite (`db_development.sqlite3`); producción también apunta a SQLite.
- La conexión `clinica` (SQL Server) está configurada, pero ningún código la usa.
- Datos actuales: 11 workflows, 13 versiones (todas borrador), 22 nodos, 0 transiciones, ningún nodo con interventor.
- **No se validó contra SQL Server.**
 
## 2. Cobertura
 
| Tabla del MER | Modelo | Tabla creada |
|---|---|---|
| INTERVENOR | Sí | `intervenor` |
| IntervenorMembership | Sí | `user_intervenor` |
| WORKFLOW, VERSION, NODE, TRANSITION | Sí | Sí |
| WORKFLOW_INSTANCE | Incompleto | No |
| PATIENT_DISCHARGE, TASK_EVENT | Vacío | No |
| TASK_INSTANCE, NOTIFICATION | No | No |
 
## 3. Comparación
 
### INTERVENOR
| Elemento | MER | Código | Acción |
|---|---|---|---|
| Atributos | name, code, description, is_active, fechas | Igual (`updated_at`) | Corregir `update_at` en el MER |
| `code` | único | único, máx. 20 | OK |
| Historial | — | `intervenors_historicalintervenor` | Agregar al MER |
 
### IntervenorMembership
| Elemento | MER | Código | Acción |
|---|---|---|---|
| Usuario | `user_id bigint` | `user varchar(128)` | **Actualizar el MER** |
| Único (usuario, interventor) | Sí (repetido dos veces) | Sí | Dejar uno en el MER |
| Índices (user, is_active), (intervenor, is_active) | Sí | Sí | OK |
| Un líder activo por equipo | No | Sí (índice filtrado) | Agregar al MER |
| `updated_at` | Sí | No se actualiza al cambiar líder o retirar | H-16 |
 
### WORKFLOW
| Elemento | MER | Código | Acción |
|---|---|---|---|
| `created_at`, `updated_at` | No | Sí | Agregar al MER |
| `code` | sin índice marcado | único + `code_idx` | Quitar `code_idx` (redundante) |
| `is_active` | — | dos índices | Quitar `is_active_idx` |
 
### WORKFLOW_VERSION
| Elemento | MER | Código | Acción |
|---|---|---|---|
| `version_number` | smallint | entero positivo, ≥1 | Indiferente; alinear |
| `created_at`, `published`, `updated_at` | No | Sí | Agregar al MER |
| Único (workflow, número) | Sí | Sí | OK |
| Una sola publicada | No | Sí | Agregar al MER |
 
### WORKFLOW_NODE
| Elemento | MER | Código | Acción |
|---|---|---|---|
| Duración y SLA | obligatorios | admiten nulo | Correcto en código: inicio y fin no tienen SLA |
| `configuration` | varchar | JSON | Actualizar MER |
| `interventor_id` | FK opcional | `SET_NULL` | Cambiar a `PROTECT` para no alterar versiones publicadas |
| Único (versión, código) e índice (versión, tipo) | Sí | Sí | OK |
| Índice en `code` | No | Sí (automático del `SlugField`) | `db_index=False` |
| Nombre del campo | `interventor_id` | igual | En TASK_INSTANCE el MER usa `intervenor_id`: unificar |
 
### WORKFLOW_TRANSITION
| Elemento | MER | Código | Acción |
|---|---|---|---|
| Único (versión, origen, destino) | Sí | **No** | **Agregar** |
| Origen ≠ destino | No | Sí | Agregar al MER |
| Nodos de la misma versión | No | No | Validar al guardar |
| `condition_config` | varchar opcional | JSON, `{}` | Actualizar MER |
 
```python
models.UniqueConstraint(
    fields=["workflow_version", "source_node", "target_node"],
    name="wf_trans_unique_edge",
),
```
 
### WORKFLOW_INSTANCE
| Elemento | MER | Código | Acción |
|---|---|---|---|
| `patient_discharge_id` | Sí | **No** | Agregar FK (`PROTECT`) e índice |
| `created_at` | obligatorio | opcional, sin `auto_now_add` | Corregir |
| Índice (versión, estado) | Sí | Sí | OK |
| Índice (estado, fecha) | No | Sí | Mantener y agregar al MER |
| Una instancia vigente por alta | No | No | Índice único filtrado, excluyendo canceladas |
 
## 4. Cambios recomendados al MER antes de programar
 
1. **Usuarios como texto.** `claimed_by_user_id`, `TASK_EVENT.user_id` y `NOTIFICATION.user_id` son `bigint`, pero OLIMPO identifica con `external_id` de texto. Usar `varchar(128)` (H-09).
2. **Servicio → workflow.** No hay relación; sin ella no se sabe qué flujo abrir. Propuesta: `WORKFLOW_ASSIGNMENT(id, clinic_id, service_external_id, workflow_id, is_active)`, único (clínica, servicio) entre las activas (H-10).
3. **Clínica.** `clinic_id` no tiene tabla: definir si es catálogo propio o identificador de OLIMPO.
4. **`service_name`** está como `bigint`: debe ser texto.
5. **`source_reference`** es opcional: debe ser obligatorio para altas sincronizadas. En SQL Server con Django, el único sobre un campo nulo se filtra y admitiría duplicados con nulo.
6. **Nulos:** `TASK_EVENT.user_id` (eventos del sistema), `NOTIFICATION.task_instance_id` y `workflow_instance_id`, y `TASK_INSTANCE.due_at` (tarea aún no activada).
7. **Reglas de transición:** si habrá condiciones como "requiere copago", ese dato debe venir en el alta o marcarse en una tarea.
8. **Reprocesos:** el único (instancia, nodo) permite que un interventor participe varias veces con nodos distintos, pero no repetir el mismo nodo. Si aseo puede devolverse, agregar un número de intento.
9. **Control de sincronización:** tabla con la última lectura y el resultado de cada corrida.
 
## 5. Índices y restricciones de las tablas nuevas
 
| Tabla | Crítico |
|---|---|
| PATIENT_DISCHARGE | único (clinic, source, source_reference); (clinic, discharged_at); (clinic, bed) |
| TASK_INSTANCE | único (instancia, nodo); (interventor, estado); (usuario, estado); (instancia, estado); (due_at, estado) |
| TASK_EVENT | (tarea, fecha) |
| NOTIFICATION | (usuario, read_at, created_at) |
 
En TASK_INSTANCE, copiar `sla_minutes` y la duración del nodo (como ya indica el MER) conserva el valor histórico.
 