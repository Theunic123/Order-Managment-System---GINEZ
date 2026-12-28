# SPEC-004 — Arranque y navegación de Operaciones

**Estado:** Implementado en rama de trabajo; pendiente de revisión y validación de despliegue.
**Alcance:** Pedidos, folios, documentos y bitácora, con cambios acotados al arranque, la navegación y la sesión.
**Restricciones:** Sin cambios a datos, tablas, columnas, RLS ni despliegue.

## Problema

La app usaba `st.tabs` para las pantallas principales. Streamlit ejecuta el cuerpo de cada pestaña en cada rerun; por ello el usuario que abría Operaciones también podía disparar consultas de Dashboard/Data Warehouse, proveedores, Torre CEDIS y MDM. Además, el módulo principal importaba motores estadísticos, ETL y visualización antes de conocer la pantalla solicitada. El arranque consultaba la tabla de usuarios para aprovisionar un administrador aun cuando había una sesión autenticada.

La autenticación guardaba identidad solo en `st.session_state`, que se pierde al recargar el navegador. El aprovisionamiento inicial también tenía una contraseña local por defecto.

## Diseño

- Operaciones es la primera opción de navegación. Un radio de página ejecuta únicamente la pantalla activa; MDM usa el mismo patrón para evitar consultas de sus tres vistas en paralelo.
- El listado de movimientos se carga solo en Operaciones o Calendario. Una caché de 15 segundos limita lecturas en reruns de widgets y se invalida después de crear, editar o enviar a papelera.
- Plotly se importa solo en Dashboard; ETL y `ventas_etl` solo en ETL; `mrp_engine` solo al pulsar Calcular Demanda.
- Las consultas y acciones de folio se concentran en `movement_service.py`, sin cambiar nombres de columnas ni la lógica de negocio.
- La cookie `ginez_session` contiene solo el identificador de usuario y una expiración firmados con HMAC-SHA256. Dura 8 horas, usa `Secure` y `SameSite=Strict`; el servidor vuelve a consultar el registro de usuario para recuperar rol y sucursal. Cerrar sesión elimina la cookie y la sesión de Streamlit.
- El secreto `AUTH_COOKIE_SECRET` es obligatorio para iniciar sesión persistente. El aprovisionamiento de primer administrador se conserva solo cuando `ADMIN_PASS` está configurado; se elimina el valor por defecto incrustado.
- No se cambia el formato de contraseña existente para no modificar datos ni esquema.

## Consultas al cambiar de pantalla

| Pantalla | Antes: trabajo automático al renderizar pestañas | Después |
| --- | --- | --- |
| Operaciones | Movimientos más consultas de las demás pestañas y MDM | Movimientos activos; caché breve |
| Dashboard | Ventas e inventario histórico | Solo al seleccionar Dashboard |
| Planeación | Proveedores y render de Planeación | Solo al seleccionar Planeación; ventas/inventario/catálogo solo al calcular |
| Torre CEDIS | Pedidos de CEDIS y DSD | Solo al seleccionar Torre CEDIS |
| ETL | Render de carga y vistas de ventas | Solo al seleccionar ETL |
| MDM | Consultas de huérfanos, catálogo y rutas en pestañas hermanas | Solo la vista MDM elegida |

El baseline ejecutaba al menos la consulta de movimientos y las consultas de Dashboard, Planeación, Torre y MDM por rerun, además de la comprobación inicial de usuarios. El total dependía del rol y de si las tablas tenían registros. En la pantalla principal optimizada solo se solicita movimientos activos, salvo que la caché de 15 segundos responda el rerun.

## Medición de importación

Medición local en procesos Python nuevos con el mismo virtualenv, comparando las importaciones de módulo que se hacían antes con las que quedan necesarias para Operaciones. Se midió una ejecución por lado con `time.perf_counter`; el paquete nuevo de cookies no estaba instalado localmente durante esta medición, así que no está incluido.

| Conjunto de importaciones | Tiempo |
| --- | ---: |
| Antes: Pandas, NumPy, Plotly, ETL, MRP, SciPy, scikit-learn, XGBoost, statsmodels y Supabase | 55.018 s |
| Después: Pandas, Streamlit, Supabase, acceso a datos, navegación, autenticación y servicio de movimientos | 4.620 s |

La importación medida bajó 50.398 s (91.6%). Es una comparación de importaciones, no una medición end-to-end de Streamlit Cloud. La carga del componente de cookies y la latencia real de Supabase requieren medición en el entorno desplegado.

## Autenticación y límites

La cookie no guarda contraseñas y no puede alterarse sin `AUTH_COOKIE_SECRET`. El vencimiento limita su duración y cerrar sesión elimina la cookie del navegador. El componente `extra-streamlit-components` administra cookies desde el cliente, por lo que no ofrece `HttpOnly`; una vulnerabilidad XSS en la app podría exponer la cookie. El cierre no puede revocar una copia robada antes de su expiración sin almacenamiento de sesiones en servidor, que requeriría una tabla nueva o un proveedor de identidad. Si se exige revocación central inmediata o cookie `HttpOnly`, la solución recomendada es OIDC o sesiones en backend en un cambio de arquitectura separado.

La tabla actual conserva hashes SHA-256 sin sal. Se deja intacta por la restricción de no tocar datos ni esquema; conviene migrar autenticación a un proveedor o a hashes con sal en una especificación separada.

Streamlit Community Cloud Free puede hibernar apps inactivas y limita CPU, memoria, disco y capacidad de ejecución. Este cambio no agrega actividad artificial ni procesos de fondo para evitar la suspensión. La disponibilidad al reabrir puede incluir un cold start.

## Pruebas y aceptación

- `python -m unittest discover -s tests -v`: pruebas de firma/expiración, navegación, permisos de página, operaciones CRUD y regresiones existentes.
- `python -m py_compile app.py auth_session.py navigation.py movement_service.py`.
- Confirmar que una recarga con cookie válida restaura el perfil, que una cookie alterada/vencida solicita login y que cerrar sesión elimina la cookie.
- Confirmar en Supabase que folios, URLs de documentos, pagos, roles, bitácora y operaciones conservan su comportamiento. Esta verificación requiere una instancia autorizada; no se hizo contra datos productivos.
- No desplegar ni cambiar datos durante este PR.
