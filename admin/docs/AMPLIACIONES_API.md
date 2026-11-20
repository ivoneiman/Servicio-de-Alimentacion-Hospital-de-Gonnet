# Ampliaciones de la API - Grupo 19

Lo que cambia respecto de la Etapa 1. Aclaramos qué decidimos nosotros.

## Convenciones
- Fechas `AAAA-MM-DD`. Fechas con hora en ISO 8601, con microsegundos y zona horaria.
- "Hoy" lo calcula el servidor con la hora de Argentina.
- Paginación con `page` y `per_page` (máximo 25).
- Todo pide `Authorization: Bearer` salvo login, Google, refresh, `/api/health` y `/api/configuration`. El 401 va primero. Pedidos, cupos, personal y entregas usan JWT en la API y conservan rutas separadas con sesión y CSRF para sus pantallas privadas.
- El Administrador tiene todos los permisos, pero no puede obtener un token del portal (login y Google responden 401). Por eso los roles de cada endpoint son los del portal; el Administrador opera desde la app privada.
- En auth, autorizaciones, residentes, catálogos, pedidos y cupos decidimos usar un solo formato de error:
  ```json
  {"status": 409, "error": "mensaje", "campos": {"campo": "mensaje"}, "detalle": {}}
  ```
  `campos` solo viene en los 400 de validación y `detalle` cuando hay datos extra. Un error inesperado da 500 con un mensaje genérico. Los 401 y 403 del token y de los permisos traen solo `error`.

## Cambios en el modelo
- SystemConfiguration es un modelo para administrar el modo mantenimiento, guardando el estado (activo o no) y mensaje a mostrar en el/los componentes. Solo el administrador tiene acceso a setear esos valores en su apartado perfil ("Configurar Mantenimiento").
- Tambien, `system_configuration.horario_corte` guarda la hora límite del día anterior. Elegimos 18:00 como valor inicial, modificable por el Administrador desde Ajustes. La migración agrega la columna a las bases existentes.
- `solicitud_comida.condicion` acepta `NULL`: los almuerzos de residentes no tienen condición.
- Nuevos `pedido.motivo_rechazo` y `pedido.rechazado_por_id`.
- Agregamos `sector.es_residentes` para marcar el sector Residentes (uno solo, con índice único).
- Agregamos la tabla `historial_autorizacion`: un registro por solicitud que cambia de estado (usuario, fecha y hora, operación, estado anterior y nuevo).
- `pedido.ultimaModificacion` sirve de control de versión: cambia cuando se edita, autoriza, corrige o rechaza el pedido.
- Agregamos la tabla `entrega.responsable_dni`, obligatoria para guardar el responsable según corresponda: la unica persona incluida en la entrega, o para el caso de entrega de más pedidos, dni de alguno de los incluidos o de un tercero.
- Agregamos a su vez `entrega.responsable_nombre` y `entrega.responsable_apellido`, que aceptan `NULL`, según el repsosnable que se seleccione (si es un tercero o no).
- Migración para bases existentes: `sql/migracion_etapa2_final.sql`. Es incremental e idempotente (se puede correr más de una vez) y agrega columnas, tablas, permisos y asignaciones a roles. La fila de `system_configuration` la crea la app en el primer acceso si no existe.

## POST /api/auth/login (cambio)
- **Rol(es):** cualquier usuario registrado. No pide `Authorization: Bearer`.
- **Entrada:** `email` y `password`.
- **Salida (200):** `access_token`, `refresh_token`, `token_type` (`Bearer`), `expires_at` y `user` (`id`, `nombreCompleto`, `role`, `email`, `sector`, `permisos`). Lo nuevo es `refresh_token`.
- **Reglas de negocio:** el token de acceso dura 30 minutos (`ACCESS_TOKEN_EXPIRES_MINUTES`) y el refresh token 12 horas (`REFRESH_TOKEN_EXPIRES_MINUTES`).
- **Errores:** 400 si falta el email o la contraseña. 401 si las credenciales son inválidas, la cuenta está deshabilitada o el usuario es Administrador.

## POST /api/auth/google (nuevo)
- **Rol(es):** cualquier usuario registrado. No pide `Authorization: Bearer`.
- **Entrada:** `credential` (o `token`): el ID token que Google le da al portal.
- **Salida (200):** lo mismo que el login.
- **Reglas de negocio:** el servidor verifica el token con `GOOGLE_CLIENT_ID` y busca al usuario por el email de Google. Tiene que estar registrado y habilitado.
- **Errores:** 400 si falta el token. 401 si el token es inválido o venció, no trae email, la cuenta está deshabilitada o el usuario es Administrador. 403 si el email no está registrado, con el mensaje "Solicita el alta al administrador". No se crean usuarios.

## POST /api/auth/refresh (nuevo)
- **Rol(es):** cualquier usuario con sesión iniciada en el portal. No pide `Authorization: Bearer`.
- **Entrada:** `refresh_token`.
- **Salida (200):** lo mismo que el login.
- **Reglas de negocio:**
  - Los tokens llevan el claim `type` (`access` o `refresh`). Un token sin `type` se toma como `access`, para no invalidar los emitidos antes del cambio.
  - Rotación: el refresh token usado se revoca y se entrega uno nuevo. Cada refresh token sirve una sola vez.
  - Un refresh token no sirve como token de acceso ni un token de acceso sirve para refrescar.
  - Se aplica el mismo chequeo de cuenta que en el login (usuario habilitado).
- **Errores:**
  - 400 si falta `refresh_token`.
  - 401 si es inválido, expiró, ya fue revocado o no es de tipo `refresh`.
  - 403 si el usuario ya no está habilitado.

## POST /api/auth/logout (cambio)
- **Rol(es):** usuario autenticado.
- **Entrada:** opcional `refresh_token`. Sin body funciona como antes.
- **Salida (204):** sin contenido.
- **Reglas de negocio:** revoca el token de acceso. Si viene `refresh_token`, es válido y es del mismo usuario, también lo revoca. Si es inválido o de otro usuario, se ignora y el logout sigue.
- **Errores:** 401 si el token de acceso falta, es inválido, expiró o está revocado.

## GET /api/auth/me
- **Rol(es):** usuario autenticado.
- **Entrada:** nada.
- **Salida (200):** `user`, con los mismos datos que el login.
- **Errores:** 401 si el token falta, es inválido, expiró o está revocado.

## GET /api/authorizations
- **Rol(es):** Servicio de Alimentación.
- **Entrada:** filtros nuevos `sector_id`, `tipo_comida`, `tipo_menu` y `condicion` (`regular`, `excepcion` o `todas`), además de fechas, `estado`, `page` y `per_page`.
- **Salida (200):** `total`, `pages`, `current_page` y `authorizations`. Cada pedido trae `ultima_modificacion` y los totales pedidos y autorizados por separado, por comida y menú, con regulares, excepciones y sin condición.
- **Reglas de negocio:**
  - Las cantidades pedidas no cambian. Las autorizadas salen de las solicitudes autorizadas (decidimos contar también las entregadas).
  - Decidimos que, con filtro de comida, menú o condición, salgan los pedidos con alguna solicitud que cumpla y los totales cuenten solo esas.
- **Errores:** 400 si un filtro es inválido.

## GET /api/authorizations/{id}
- **Rol(es):** Servicio de Alimentación.
- **Entrada:** el id del pedido.
- **Salida (200):** agrega `ultima_modificacion`, `motivo_rechazo`, `revision` (quién revisó y cuándo) y, por solicitud, `condicion` (puede ser `null`) y `entregada`.
- **Reglas de negocio:** agregamos `permisos_ui`: qué se puede hacer con el pedido y, si no, por qué (`dia_anterior`, `rechazado` o `entregas_registradas`). Lo calcula el servidor.
- **Errores:** 404 si el pedido no existe.

## PUT /api/authorizations/{id}
- **Rol(es):** Servicio de Alimentación.
- **Entrada:** `ultima_modificacion`, `decisiones` (un `{solicitud_id, autorizada}` por cada solicitud del pedido) y `motivo`.
- **Salida (200):** el detalle actualizado, igual que el GET.
- **Reglas de negocio:**
  - Pedido de un día anterior: solo lectura.
  - Pedido autorizado: se puede corregir si es de hoy o futuro y no tiene comidas entregadas.
  - Pedido rechazado: no se puede autorizar.
  - Decidimos que si se autoriza o corrige todo como "no autorizado", el pedido quede rechazado, con `motivo` obligatorio y sin vuelta atrás. Si no, `motivo` es opcional.
  - Mandar las mismas decisiones otra vez no cambia nada ni genera versión nueva.
- **Errores:**
  - 400 si el cuerpo es inválido, falta la decisión de alguna solicitud o hay una que no pertenece al pedido.
  - 404 si el pedido no existe.
  - 409 si el pedido es de un día anterior, está rechazado, tiene entregas o cambió la versión.
  - El 409 de versión va antes que el 400 de "solicitud que no pertenece al pedido". Lo decidimos así porque si el Jefe de Servicio cambió el pedido, las solicitudes pueden tener otros ids.

## POST /api/authorizations/{id}/reject
- **Rol(es):** Servicio de Alimentación.
- **Entrada:** `motivo` (obligatorio, máximo 255 caracteres) y `ultima_modificacion`. La versión la agregamos nosotros, como en el PUT, para no rechazar un pedido que alguien acaba de cambiar.
- **Salida (200):** el detalle actualizado.
- **Reglas de negocio:** si el pedido ya estaba autorizado no se rechaza: se corrige marcando todo como no autorizado.
- **Errores:**
  - 400 si falta el motivo, es muy largo o falta `ultima_modificacion`.
  - 404 si el pedido no existe.
  - 409 si es de un día anterior, ya está rechazado, ya está autorizado o cambió la versión.

## GET /api/authorization-dates (nuevo)
- **Rol(es):** Servicio de Alimentación.
- **Entrada:** `fecha_desde` y `fecha_hasta` (obligatorias); opcionales `sector_id` y `estado`.
- **Salida (200):** por cada fecha con pedidos, cuántos hay pendientes, autorizados y rechazados. Además `fecha_anterior_con_datos` y `fecha_siguiente_con_datos`.
- **Reglas de negocio:**
  - Lo agregamos porque el calendario necesita saber qué días tienen pedidos.
  - Decidimos sumar las fechas anterior y siguiente para que las flechas salten a días con pedidos.
  - Rango de 93 días como máximo (decisión nuestra).
- **Errores:** 400 si faltan las fechas, son inválidas o el rango es muy largo.

## POST /api/resident-lunches (nuevo)
- **Rol(es):** Servicio de Alimentación.
- **Entrada:** `fecha_desde`, `fecha_hasta` (opcional) y `excluir`.
  - `excluir` es una lista de DNI: es el `person_id` del enunciado, porque en el sistema la persona se identifica por su DNI.
- **Salida (201):** `generados` (cuántos), `pedidos` (por fecha) y `omitidos`, cada uno con su motivo: `excluido`, `ya_generado`, `ya_asignado` (con el sector) o `pedido_rechazado`.
- **Reglas de negocio:**
  - Por cada fecha y residente activo crea un almuerzo autorizado, sin condición ni cupo, en el pedido de Residentes de esa fecha (si no existe, lo crea).
  - Decidimos omitir al residente que ya tiene almuerzo en otro sector con pedido pendiente o autorizado; si está rechazado o no autorizado, se le genera igual.
  - Rango de 31 días como máximo (decisión nuestra).
- **Errores:**
  - 400 si hay fechas pasadas o inválidas, un DNI mal formado o no existe el sector Residentes.
  - 409 si otra generación se guardó al mismo tiempo.

## GET /api/requests/ (cambio)
- **Rol(es):** Jefe de Servicio (su sector). Permiso `request_index`.
- **Errores:** 400 si las fechas, el rango o los filtros son inválidos.

## GET /api/requests/{id} (cambio)
- **Rol(es):** Jefe de Servicio (su sector). Permiso `request_show`.
- **Salida (200):** agrega `motivo_rechazo`, que puede ser `null`, y `totales_autorizados`, separados por comida y menú. `totales` conserva las cantidades pedidas; las autorizadas cuentan solicitudes autorizadas y entregadas. Las solicitudes se devuelven en orden de incorporación. La condición puede ser `null` para almuerzos de residentes.

## POST /api/requests/preview y POST /api/requests/{id}/preview (nuevo)
- **Rol(es):** Jefe de Servicio (su sector). Permisos `request_new` y `request_update`, respectivamente.
- **Entrada:** las personas y comidas que se quieren crear o guardar. En la edición también se recibe el id del pedido en la URL.
- **Salida (200):** devuelve, por comida, el cupo disponible y cada persona con su tipo de menú y la condición Regular o Excepción que tendría al guardar.
- **Reglas de negocio:** permite mostrar el resultado antes de confirmar sin modificar la base de datos. La condición se calcula en el servidor con las mismas reglas que se aplican al guardar.
- **Errores:** los mismos errores de validación y permisos que corresponden a la creación o edición del pedido.

## POST /api/requests/ (cambio)
- **Rol(es):** Jefe de Servicio (su sector). Permiso `request_new`.
- **Entrada:** agrega `excluir_fechas`, lista opcional de fechas dentro de `desde` y `hasta`. No admite repetidos ni excluir todo el período.
- **Reglas de negocio:**
  - Solo se crean pedidos para sectores activos; si el sector está inactivo se responde 400.
  - Se verifica el corte del día anterior con la hora configurada y el reloj del servidor. Si alguna fecha seleccionada venció, no se registra ningún día de la carga. Las fechas excluidas no se comprueban.
  - Un residente no puede tener la misma comida y fecha asignada en otro sector o en los almuerzos generados.
  - Todas las periodicidades generan un pedido por cada día comprendido entre `desde` y `hasta`, salvo las fechas excluidas. Sin `hasta`, se crea para un solo día.
  - Las primeras personas de cada comida, hasta llenar el cupo, quedan como Regular y el resto como Excepción.
  - Si alguna fecha seleccionada ya tiene pedido, no se guarda ninguna fecha de la carga (decisión nuestra).
- **Errores:** 400 por datos inválidos o fechas pasadas/fuera de corte (los errores de fecha incluyen `detalle.fechas`); 404 si el sector no existe; 409 si ya hay pedidos, con `detalle.fechas` que incluye `fecha` y `request_id`, o si un residente ya tiene esa comida asignada, indicando persona, fecha, comida y sector.

## PUT /api/requests/{id} (cambio)
- **Rol(es):** Jefe de Servicio (su sector). Permiso `request_update`.
- **Reglas de negocio:** las solicitudes mantenidas conservan su orden y las nuevas van al final; se recalcula Regular/Excepción con el cupo actual. Se comprueban el corte y las asignaciones del residente en otros sectores.
- **Errores:** 400 por datos inválidos o corte vencido, indicando las fechas en `detalle.fechas`; 409 si un residente ya tiene esa comida y fecha asignada en otro sector, indicando el conflicto.

## DELETE /api/requests/{id} (cambio)
- **Rol(es):** Jefe de Servicio (su sector). Permiso `request_destroy`.
- **Errores:** 400 si pasó el corte del pedido, con la fecha en `detalle.fechas`.

## GET /api/quotas/ (cambio)
- **Rol(es):** Servicio de Alimentación, Jefe de Servicio (su sector) y Sector Comedor. Permiso `quota_index`.
- **Salida (200):** agrega `pages`, cantidad total de páginas, con mínimo 1 aunque no haya cupos.

## GET /api/quotas/{id} (cambio)
- **Rol(es):** Servicio de Alimentación, Jefe de Servicio (su sector) y Sector Comedor. Permiso `quota_show`.

## POST /api/quotas/ (cambio)
- **Rol(es):** Servicio de Alimentación. Permiso `quota_new`.
- **Reglas de negocio:** no se permiten cupos para el sector Residentes.
- **Errores:** 400 si los datos o el sector son inválidos; 409 si ya existe un cupo para ese sector y comida (antes 400).

## PUT /api/quotas/{id} (cambio)
- **Rol(es):** Servicio de Alimentación. Permiso `quota_update`.
- **Reglas de negocio:** se permite reducir el cupo sin cambiar las condiciones de solicitudes existentes. No se permiten cupos para Residentes.
- **Errores:** 400 si los datos o el sector son inválidos; 409 si se repite sector y comida (antes 400).

## DELETE /api/quotas/{id} (cambio)
- **Rol(es):** Servicio de Alimentación. Permiso `quota_destroy`.

## GET /api/configuration (nuevo)
- **Rol(es):** cualquier usuario, incluso sin iniciar sesión. No pide token.
- **Salida (200):** `horario_corte` en formato `HH:MM`, `maintenance_mode`, `maintenance_message`, `per_page` (registros por página: 5, 10, 15, 20 o 25) y `horarios_comidas`, con `desde` y `hasta` en `HH:MM` por comida, por ejemplo `{"desayuno": {"desde": "05:00", "hasta": "11:00"}, ...}`.
- **Reglas de negocio:** devuelve los valores actuales y la respuesta no se almacena en caché. La modificación del horario se realiza en Ajustes de la app privada, únicamente por el Administrador. Si en un horario de comida `hasta` es menor que `desde`, la comida cruza la medianoche (por ejemplo, la cena de 19:00 a 05:00); `desde` igual a `hasta` no se acepta. Sigue respondiendo con el modo mantenimiento activo, para que el portal sepa que tiene que mostrar la pantalla de mantenimiento.

## GET /api/menu-types y GET /api/personnel-types
- **Rol(es):** todos los roles.
- **Entrada:** nada.
- **Salida (200):** `menu_types` o `personnel_types`, cada uno con `id` y `nombre`.
- **Reglas de negocio:** catálogo completo, sin paginar (decisión nuestra).

## GET /api/health
- **Rol(es):** ninguno, no pide token.
- **Salida (200):** `status` y `message`.
- **Reglas de negocio:** lo agregamos para que el modo kiosco detecte si se cortó la conexión. Sigue respondiendo con el modo mantenimiento activo.

## GET /api/personnel (cambio)
- **Rol(es):** Jefe de Servicio (su sector), Servicio de Alimentación y Sector Comedor. Permiso `listar_personal`.
- **Entrada:** filtros opcionales `dni`, `nombre`, `tipo_id`, `sector_id`, `tipo_menu_id`, `activo` (por defecto `true`), `sort_by`, `direction`, `page` y `per_page`. El listado no usa el parámetro `fecha`.
- **Salida (200):** `total`, `pages`, `current_page` y `personnel`. Cada persona trae `dni`, `nombreCompleto`, `tipo_id`, `tipoPersona`, `tipoMenu_id`, `tipoMenu`, `sector_id`, `sector`, `activo` y `fechaCreacion`.
- **Reglas de negocio:** cada persona tiene su sector actual (`sector_id`) en vez de una asignación vigente. Al Jefe de Servicio se le aplica siempre su propio sector, aunque mande otro `sector_id`.

## GET /api/personnel/{dni}
- **Rol(es):** Jefe de Servicio (su sector), Servicio de Alimentación y Sector Comedor. Permiso `listar_personal`.
- **Entrada:** el DNI de la persona (es el `id` del enunciado).
- **Salida (200):** la persona, con los mismos campos que el listado.
- **Errores:** 403 si un Jefe de Servicio pide una persona de otro sector. 404 si no existe.

## POST /api/personnel/crear-personal (cambio de ruta)
- **Rol(es):** Jefe de Servicio (su sector) y Servicio de Alimentación. Permiso `crear_personal`.
- **Entrada:** `dni`, `nombreCompleto`, `tipo_id`, `tipoMenu_id` y `sector_id`. El alta está en `/crear-personal` en lugar de `POST /api/personnel`.
- **Salida (201):** la persona creada.
- **Reglas de negocio:** el DNI tiene 7 u 8 dígitos. El Jefe de Servicio solo crea personal de su sector y no puede crear Residentes. El personal que no es Residente necesita sector.
- **Errores:** 400 si faltan datos o tienen formato inválido. 404 si el tipo, el menú o el sector no existen. 409 si el DNI ya está registrado.

## PUT /api/personnel/{dni} y DELETE /api/personnel/{dni}
- **Rol(es):** Jefe de Servicio (su sector) y Servicio de Alimentación. Permisos `editar_personal` y `eliminar_personal`.
- **Entrada:** el PUT recibe los mismos campos que el alta.
- **Salida (200):** el PUT devuelve la persona actualizada. El DELETE devuelve `status` (`deleted` o `deactivated`) y `message`.
- **Reglas de negocio:** si la persona tiene registros históricos, el DELETE la desactiva en vez de borrarla (decisión nuestra). El Jefe de Servicio no puede operar sobre personal de otro sector ni sobre Residentes.
- **Errores:** 403 si un Jefe de Servicio opera sobre otro sector o sobre un Residente. 404 si la persona no existe.

## GET /api/personnel/metadata (nuevo)
- **Rol(es):** los mismos que el listado. Permiso `listar_personal`.
- **Salida (200):** `tipos_personal`, `tipos_menu` y `sectores`, cada uno con `id` y `nombre`, para armar los filtros y el formulario.

## POST /api/personnel/import-preview y /import-confirm (nuevo)
- **Rol(es):** Jefe de Servicio (su sector) y Servicio de Alimentación. Permiso `importar_personal`.
- **Entrada:** `import-preview` recibe el archivo `archivo_csv` (multipart). `import-confirm` recibe `registros_seleccionados`, las filas elegidas de la previsualización.
- **Salida (200):** `import-preview` devuelve la previsualización (nuevos, existentes y errores). `import-confirm` devuelve `message` e `importados`.
- **Reglas de negocio:** la importación es en dos pasos para que el usuario revise antes de guardar. Nada se guarda en la previsualización.
- **Errores:** 400 si falta el archivo o no se seleccionó ningún registro.

## POST /api/delivery (cambio)
- **Rol(es):** Sector Comedor y Servicio de Alimentación.
- **Entrada:** dni de personal con su tipo de comida solicitado (desayuno, almuerzo, etc).
- **Errores:** 400 si falta el responsable en un retiro de varias 
personas o si el DNI del tercero no tiene un formato válido
- **Reglas de negocio:**
  - El tipo de menú no se recibe como dato del cliente: el sistema lo toma de la solicitud autorizada correspondiente
  - Si se incluye una sola persona, esa persona queda asignada automáticamente como responsable y no hace falta asignar un responsable manualmente
  - Si se incluyen al menos 2 personas distintas, es obligatorio seleccionar un `responsable` . Para seleccionar una de las personas incluidas en la entrega, se guarda solo su DNI (seleccionable desde un selector, no se ingresa manualmente).
  - Para que el responsable sea un tercero no registrado, se ingresan `dni`, `nombre` y `apellido` del responsable, manualmente.

  El registro ahora se realiza en dos pasos:

  1. Agregar una comida al listado temporal: **POST /api/delivery/registration/add**
    Requiere el permiso delivery_register_add. Recibe un DNI y un tipo de comida; verifica que la persona tenga autorización vigente y que la comida no haya sido entregada. No registra la entrega: devuelve los datos de la persona y el menú para agregarla al registro.

  2. Confirmar el registro de entregas: **POST /api/delivery/**
  Requiere el permiso delivery_register. Recibe el conjunto de comidas reunidas en el paso anterior y, cuando corresponda, los datos del responsable. Este paso realiza el registro efectivo de las entregas en el sistema, y devuelve 201 Created si se pudo concretar la operación

  En la app privada esto también fue corregido, por los cambios en el modelo de `entrega` de la base de datos, que se debieron aplicar por lo del responsable, y para que la funcionalidad quede lo más similar posible entre app privada y pública.
  Existen entonces los pasos equivalentes en el controlador de la app privada **deliveryController.py** (**POST /api/deliveries/register/add** y **POST /api/deliveries/**). Esas rutas `/api/deliveries/...` son pantallas de la app privada, con sesión y CSRF; la API del portal es `/api/delivery/...`.

## GET /api/delivery/list (nuevo)
- **Rol(es):** Servicio de Alimentación y Sector Comedor. Permiso `delivery_index`.
- **Entrada:** filtros opcionales `fecha_desde`, `fecha_hasta`, `sector_id` y `tipo_comida`, más `page` y `per_page`.
- **Salida (200):** `total`, `pages`, `current_page`, `per_page`, `deliveries`, los `filters` aplicados, y `sectores` y `tipos_comida` para los filtros.
- **Errores:** 400 si las fechas son inválidas o la inicial es posterior a la final.

## GET /api/delivery/detail/{id} (nuevo)
- **Rol(es):** Servicio de Alimentación y Sector Comedor. Permiso `delivery_index_detail`.
- **Entrada:** el id de la entrega.
- **Salida (200):** el detalle de la entrega, con las comidas y el responsable.
- **Errores:** 404 si la entrega no existe.

## GET /api/delivery/summary/data (nuevo)
- **Rol(es):** Servicio de Alimentación y Sector Comedor. Permiso `delivery_summary`.
- **Entrada:** opcionales `fecha` (por defecto hoy), `tipo_comida` y `sector`.
- **Salida (200):** `summary` con las solicitudes autorizadas y las entregas realizadas, los `filters` aplicados, y `sectores` y `tipos_comida`.
- **Errores:** 400 si la fecha, la comida o el sector son inválidos.

## GET /api/auth-meals (cambio)
- **Rol(es):** Servicio de Alimentación (y Sector Comedor, pero el cambio es para el primer rol solamente).
- **Entrada:** Se acepta además de lo anteriormente definido en la app privada, el parámetro opcional 'formato=csv', permitiendo exportar en este formato el listado generado para los filtros recibidos
- **Errores:** 400 si falta el rango de fechas o rango inválido (el rango de fechas es obligatorio solo para cuando se exporta con este endpoint desde el módulo de autorizaciones; si es para exportar desde el listado de authorized meals, este error se lanza si no se especifica ninguna fecha de autorización, en los filtros del listado), o el valor de formato es inválido(en este caso solo existe CSV); 403 si lo invoca un usuario sin rol Servicio de Alimentación.
- **Reglas de negocio:** 
  - El CSV tiene una fila por fecha y persona con las columnas apellido y nombre, DNI, sector, desayuno, almuerzo, merienda, cena y tipo de menú.
  Agregamos la columna "fecha" junto a "persona" para poder diferenciar las comidas de distintas fechas de una misma persona, que pueden aparecer en el caso de la exportacion entre dos fechas en el módulo de autorización.
  - Los estados en el CSV exportado son: Pendiente (de entrega), Entregada, No Solicitada y Rechazada (este último para cuando se rechaza la autorización a esa comida)

## GET /api/summaries/requests, /authorizations y /deliveries (cambio)
- **Rol(es):** pedidos: Jefe de Servicio y Servicio de Alimentación; autorizaciones: Servicio de Alimentación; entregas: Servicio de Alimentación y Sector Comedor.
- **Entrada:** se agrega `condicion` como filtro y como `agrupamiento`. Con `formato` (`csv`, `xlsx` o `pdf`) se descarga el archivo, , estas incluyen detalle por tipo de comida y menú.
- **Salida (200):** los totales separan regulares, excepciones y residentes. El CSV va en UTF-8 con BOM.
- **Reglas de negocio:**
  - Para exportar, el rango de fechas es obligatorio. Mismos filtros que el JSON.
  - Solo exporta el Servicio de Alimentación.
- **Errores:** 400 si falta el rango al exportar o un filtro es inválido. 403 si otro rol pide exportar.

## GET /api/summaries/metadata (nuevo)
- **Rol(es):** Jefe de Servicio, Servicio de Alimentación y Sector Comedor. Permiso `summary_index`.
- **Salida (200):** `sectores` y `tipos_menu`, para los filtros de los reportes.

## GET /api/summaries/comparison (nuevo)
- **Rol(es):** Servicio de Alimentación. Permiso `summary_comparison_show`.
- **Entrada:** filtros opcionales identicos a los otros resumenes ('agrupamiento', 'fecha_desde', 'fecha_hasta', 'sector','tipo_menu','tipo_comida','condicion'). Con `formato` (`csv`, `xlsx` o `pdf`) se descarga el archivo, estas incluyen detalle por tipo de comida y menú.
- **Salida (200):** los totales separan regulares, excepciones y residentes. Muestra totales pedidas, autorizadas y entregadas y diferencias. El CSV va en UTF-8 con BOM.
- **Reglas de negocio:**
  - Para exportar, el rango de fechas es obligatorio. Mismos filtros que el JSON.
- **Errores:** 400 si falta el rango al exportar o un filtro es inválido.

## GET y POST /settings/maintenance (nuevo, app privada)
- **Rol(es):** Administrador, con sesión de la app privada y CSRF.
- **Entrada:** el POST recibe `maintenance_mode` (checkbox) y `maintenance_message`.
- **Salida:** el GET muestra el formulario. El POST guarda y redirige con un mensaje.
- **Reglas de negocio:**
  - El mensaje institucional no puede estar vacío.
  - Con el modo activo, toda la app privada y la API responden 503, salvo `/settings/maintenance`, los login y logout de la app privada y de la API (`/auth/login`, `/auth/logout`, `/api/auth/login`, `/api/auth/google`, `/api/auth/refresh`, `/api/auth/logout`), `/api/configuration` y `/api/health`. Así el Administrador puede volver a entrar a desactivarlo.
  - El Administrador con sesión sigue navegando la app privada.
- **Errores:** en la API, el 503 trae `{"error": <mensaje de mantenimiento>, "status": 503}`; el portal lo detecta y muestra la pantalla de mantenimiento.

## GET /api/sectors/{sector_id}/personnel (cambio)
- **Rol(es):** Jefe de Servicio, Servicio Alimentacion y Sector Comedor. Y administrador en app privada
- **Entrada:** id de sector. Ya no se usan los parámetros de fecha.
- **Salida (200):** listado del personal activo perteneciente al sector
- **Reglas de negocio:**
  - Jefe de Servicio que pide un sector distinto al propio recibe error 403
- **Errores:** 403 si Jefe de Servicio pide sector distinto al propio. 404 si sector no existe

## POST /api/sectors, PUT /api/sectors/{sector_id} y DELETE /api/sectors/{sector_id}
- **Rol(es):** solo Administrador (permisos `sector_new`, `sector_update` y `sector_destroy`). Como el Administrador no obtiene token del portal, en la práctica los sectores se administran desde la app privada.
- **Entrada:** POST y PUT reciben los datos del sector y `jefes_ids`, la lista de jefes asignados.
- **Salida:** 201 (POST) o 200 (PUT) con `message` y `sector`. El DELETE devuelve 200 con `message` y `resultado`.
- **Reglas de negocio:** el DELETE desactiva el sector si tiene registros históricos o dependencias activas, en vez de borrarlo.
- **Errores:** 400 si los datos son inválidos. 404 si el sector no existe. 409 si hay un conflicto (nombre repetido o dependencias).

