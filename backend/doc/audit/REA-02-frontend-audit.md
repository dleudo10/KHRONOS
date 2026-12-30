# REA-02 · Auditoría del frontend
 
**Commit:** `a6d721a` · **Fecha:** 2026-12-29
**Método:** lectura del código, `npm run build`, `npm run lint` y `npm audit`. No se probó la interfaz en un navegador.
 
## 1. Resumen
 
- **El build falla** (H-03). `vite build` solo sí genera el paquete (JS de 874 kB), pero `tsc` se detiene antes.
- Conectados a la API: Interventores, lista y detalle de Workflows y lectura del Builder.
- Con datos fijos: Dashboard, Giro de camas, Mis tareas, Notificaciones, Analytics y Auditoría.
- **El Builder no guarda ni publica**, aunque muestra mensajes de éxito (H-05).
 
## 2. Stack
 
React 19, TypeScript 6, Vite 8, React Router 7, TanStack Query 5, React Hook Form + Zod 4, Axios, `react-oidc-context`, Tailwind 4.
`zustand`, `@dagrejs/dagre`, `sonner` y `tailwind-merge` están instalados y no se importan. `@xyflow/react` solo lo usan componentes muertos.
 
## 3. Inventario de pantallas
 
| Ruta | Pantalla | Estado | Observaciones |
|---|---|---|---|
| `/interventores` | Interventores y miembros | **Casi completa** | Lista, tarjetas, filtros, paginación, crear, editar, estado, miembros y líder. |
| `/workflows` | Lista de workflows | Parcial | Buscar no reinicia la página (H-20). La columna "Versión publicada" muestra la fecha de la última versión, no de la publicada. |
| `/workflows/:id/details` | Versiones | Parcial | "Crear nueva versión" falla (H-02) y no muestra el error. "Publicar", "Archivar" y "Consultar definición" no funcionan (H-19). |
| `/workflows/:id_workflow/version/:id_workflow_version/builder` | Builder | Parcial | Editor completo en memoria (nodos, relaciones, reglas, deshacer, validar, simular). Sin persistencia. |
| `/dashboard` | Dashboard | Maqueta | Cifras fijas y saludo con nombre fijo. |
| `/giro-camas` | Giro de camas | Maqueta | Camas en `BedCard.tsx`; filtros y botones sin acción. |
| `/mis-tareas` | Mis tareas | Maqueta | 3 tareas fijas; acciones comentadas. |
| `/notificaciones` | Notificaciones | Maqueta | Contador fijo en 3. |
| `/analytics` | Analytics | Maqueta | Cifras fijas. |
| `/auditoria` | Auditoría | Maqueta | Tiene botón "Crear Auditoría"; una auditoría debería ser de solo lectura. |
| `/preview` | Prototipo | Eliminar | **Accesible sin sesión** (H-22). |
| `/preview2` | Prototipo | Eliminar | 6.137 líneas con contenido. |
 
## 4. Formularios
 
| Formulario | Validación | Observaciones |
|---|---|---|
| `IntervenorDrawer` | Zod: nombre ≤200, código 2–20, descripción ≤500 | La unicidad solo se compara con la página cargada; el servidor es quien manda. Muestra el código en mayúsculas al escribir, pero se guarda en minúsculas. |
| `WorkflowDrawer` | Zod, mismas reglas | Igual limitación. El backend admite códigos de 200. |
| `MemberDrawer` | Exige seleccionar usuario | Solo muestra 10 usuarios, sin paginar, e incluye los que ya son miembros. |
| `NodeConfigPanel` | Sin Zod; se valida al publicar | Los campos de reglas ("Requiere copago", "Estado de facturación") no existen en los datos del alta. |
 
## 5. Hooks
 
| Grupo | Hooks |
|---|---|
| Interventores | `useGetIntervenors`, `useGetIntervenorsSummary`, `useGetMembers`, `useGetAssignableUsers`, `useSaveIntervenor`, `useChangeIntervenorStatus`, `useAddMember`, `useSetLeader`, `useRemoveMember` |
| Workflows | `useGetWorkflows`, `useDetailsWorkflow`, `useSummaryKpis`, `useSaveWorkflow`, `useAddNewWorkflowVersion` |
| Compartidos | `useAnchoredMenu`, `useDebouncedValue`, `useEscapeKey`, `useUnreadNotifications` (valor fijo) |
 
Faltan: guardar grafo, publicar, archivar, tareas, camas, notificaciones y métricas.
 
## 6. Servicios HTTP
 
| Cliente / servicio | Uso |
|---|---|
| `api/http.ts` | API de Khronos; agrega el token y trata el 401. |
| `api/olimpoHttp.ts` | API de OLIMPO; **no** trata el 401. |
| `intervenors.api.ts`, `members.api.ts`, `workflows.api.ts` | Peticiones por módulo. |
| `users.api.ts` | No se usa. |
 
- `details` se llama sin barra final y Django responde 301 antes de contestar: agregar `/`.
- `endpoints.ts` define `member(id, memberId)`, ruta que no existe en el backend.
- `createWorkflow` deja un `console.log`; el Builder imprime el payload con `console.info`.
 
## 7. Estados
 
- Servidor: TanStack Query (`staleTime` 30 s, 1 reintento).
- UI: `useState` local y `LayoutContext`.
- El Builder concentra unos 15 estados y pasa casi 20 props a sus hijos. Antes de agregar persistencia conviene un `useReducer` o un store.
- No avisa al salir con cambios sin guardar.
 
## 8. Sesión
 
- OIDC con código de autorización; token en `sessionStorage`; renovación fallida o 401 cierran la sesión.
- La interfaz no oculta acciones según permisos.
- La pantalla sin sesión dice "TaskFlow" (texto heredado de otra app).
- `PublicRoute.tsx` usa una variable que no existe y nadie lo importa: borrarlo.
 
## 9. Otros hallazgos
 
- El Builder pide 100 interventores y el backend entrega máximo 30 (H-18).
- `GraphCanvas` recibe el estado de carga del workflow en lugar del de interventores (`WorkflowBuilder.tsx:449`).
- Los componentes de `components/workflow/` no se usan.
- `base.md` y el `README.md` de interventores describen contratos que ya no coinciden; el `README.md` del frontend es la plantilla de Vite.
 
## 10. Para que compile
 
1. Renombrar `usechangeIntervenorStatus.ts` a `useChangeIntervenorStatus.ts` con `git mv` (Windows ignora mayúsculas en nombres de archivo y Linux no).
2. Borrar `routes/PublicRoute.tsx`.
3. Borrar `Prueba.tsx`, `Prueba2.tsx` y sus dos rutas e imports en `AppRoutes.tsx`.
4. En `WorkflowDetails.tsx`, borrar `handleSelect`, `detailRef`, los imports `useRef` y `STACKED_LAYOUT_BREAKPOINT`, y dejar `const [selectedId] = …` (`selected` sí se usa en el menú).
 
Con estos cuatro pasos `npm run build` terminó sin errores en la copia local.
 
`npm run lint` reporta además 19 errores y 2 advertencias.
 