# REA-05 · Deuda técnica y funcionalidades parciales
 
**Commit:** `a6d721a` · **Fecha:** 2026-12-29
 
**P0** bloquea o expone · **P1** antes de operar · **P2** en los próximos sprints · **P3** cuando haya espacio
 
| ID | P | Hallazgo | Impacto | Siguiente acción |
|---|---|---|---|---|
| H-01 | P0 | `DELETE` sin permiso en interventores y workflows | Cualquier usuario autenticado borra datos | C-2 (REA-03) |
| H-02 | P0 | Crear versión siempre da 400 | No se puede versionar un flujo | C-7 |
| H-03 | P0 | El build del frontend falla | No se puede desplegar | REA-02, sección 10 |
| H-04 | P0 | Falta `drf-spectacular` en `requirements.txt` | Una instalación limpia no arranca | Agregar `drf-spectacular==0.30.0` |
| H-05 | P0 | Builder sin guardar ni publicar, pero informa éxito | El usuario cree que guardó y pierde el trabajo | Deshabilitar botones; crear endpoints y validación en servidor |
| H-06 | P1 | `details` sin permiso; lo no declarado se permite | Fuga de información y riesgo en acciones nuevas | C-6 y negar por defecto en `HasPermission` |
| H-07 | P1 | Errores 500 (código en mayúsculas, campos omitidos) | Fallos visibles al usuario | C-1, C-4, C-5 |
| H-08 | P1 | `status` interpreta `"false"` como verdadero y alterna sin cuerpo | Cambios de estado equivocados | C-3 |
| H-09 | P1 | MER con usuarios `bigint`; OLIMPO usa texto | Habría que migrar después | Corregir MER antes de crear tareas |
| H-10 | P1 | Sin relación servicio → workflow | No se puede tener un flujo por servicio | Diseñar `WORKFLOW_ASSIGNMENT` |
| H-11 | P1 | Sin integración de altas | No inicia ningún proceso | Validar la consulta; modelo y tarea idempotente |
| H-12 | P1 | Instancias, tareas, eventos y notificaciones sin implementar | No se miden tiempos | Implementar tras ajustar el MER |
| H-13 | P1 | Producción incompleta: SQLite, URL de OLIMPO fijas, sin `STATIC_ROOT`, HTTP | No es desplegable con seguridad | REA-06 |
| H-14 | P1 | Sin pruebas automatizadas | Regresiones invisibles | Empezar por los casos de REA-03 |
| H-15 | P1 | `npm audit`: 16 vulnerabilidades (2 críticas, 4 altas); una crítica en el servidor de desarrollo de Vite | Ejecución remota si el servidor se expone a la red | `npm audit fix` y volver a compilar |
| H-16 | P2 | `.update()` no genera historial; `update_fields` omite `updated_at` | Auditoría incompleta | Guardar instancia por instancia e incluir `updated_at` |
| H-17 | P2 | Se agregan usuarios inexistentes o a equipos inactivos | Tareas sin responsable real | Validar contra OLIMPO y el estado |
| H-18 | P2 | Builder pide 100 interventores, máximo 30 | No aparecen todos | Endpoint de opciones sin paginar o subir el máximo |
| H-19 | P2 | Publicar, archivar y consultar no funcionan en el detalle | Acciones que redirigen al dashboard o no hacen nada | Ocultarlas hasta tener endpoints |
| H-20 | P2 | Buscar workflows no reinicia la página | Error de carga estando en página 2 o más | `setPage(1)` en el buscador |
| H-21 | P2 | La versión nueva no copia la anterior, aunque la UI lo dice | Hay que rehacer el flujo | Clonar nodos y transiciones |
| H-22 | P2 | `/preview` público, prototipos y componentes muertos | Superficie expuesta y ruido | Borrar |
| H-23 | P2 | `db_development.sqlite3` y `frontend/.env` versionados | Identificadores de usuarios en un repo público | `git rm --cached`, ignorar y crear `.env.example` |
| H-24 | P2 | Selector de usuarios: solo 10 e incluye miembros | No se encuentran personas | Paginar y excluir miembros |
| H-25 | P2 | Perfiles de OLIMPO sin manejar paginación (por verificar) | Miembros sin nombre | Confirmar el contrato |
| H-26 | P3 | Índices redundantes | Escrituras más lentas | REA-04 |
| H-27 | P3 | KPIs de interventor fijos (pendientes, promedio, SLA) | Datos que parecen reales | Calcular al existir tareas |
| H-28 | P3 | Documentación desactualizada y dependencias sin uso | Confusión | Limpiar |
 
## Funcionalidades parciales
 
| Funcionalidad | Hecho | Falta |
|---|---|---|
| Interventores | API y pantalla | Validaciones, KPIs reales |
| Workflows | Definición y lectura del grafo | Guardar, publicar, archivar, clonar |
| Operación | Parte de `WorkflowInstance` | Todo lo demás |
| Dashboard, camas, tareas, avisos, analytics, auditoría | Maquetas | API y conexión |
 
## Plan propuesto
 
| Sprint | Objetivo | Incluye |
|---|---|---|
| 0 · Estabilizar | Todo compila, instala y es seguro | H-01 a H-04, H-06 a H-08, H-15 |
| 1 · Flujos | Configurar y publicar un flujo | H-05, H-09, H-10, H-18 a H-21, pruebas |
| 2 · Altas | Cada alta crea una instancia | H-11, base de datos definitiva |
| 3 · Ejecución | Tareas con tiempos y SLA | H-12 |
| 4 · Visibilidad y salida | Tablero, avisos y métricas reales; piloto | H-13, H-27 |
 