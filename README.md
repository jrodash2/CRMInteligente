# CRMInteligente
Sistema CRM inteligente con WhatsApp Business, correo electrónico, inteligencia artificial y automatizaciones comerciales.

## Instalación local
Python 3.12+. Crear entorno virtual, instalar requirements.txt, copiar .env.example a .env, generar SECRET_KEY y configurar DEBUG=1. Ejecutar:

```sh
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Namecheap cPanel
Verificar versiones de Python y MariaDB y disponibilidad de mysqlclient. Crear aplicación Python con Passenger: startup file passenger_wsgi.py, entry point application. Configurar variables de entorno y MariaDB, ejecutar migraciones y collectstatic. Configurar servicio de archivos estáticos, HTTPS y comprobar redirecciones SSL. Mantener .env fuera del directorio público. Las futuras tareas usarán cron y comandos Django.

## Estado
Base Django, migración inicial, login, dashboard, clientes, consentimiento y pruebas incluidas (ejecución pendiente). Asignar permisos de clientes a usuarios mediante el administrador Django. Pendientes: campañas, API Meta, webhooks, IA, correo y despliegue. No se enviarán mensajes sin consentimiento documentado y plantillas autorizadas cuando correspondan.

## Pruebas
Con DEBUG=1 y PostgreSQL local configurado, ejecutar `python manage.py test` y `python manage.py check`.

## WhatsApp — fase inicial
Configurar las variables WHATSAPP_* en .env privado. Usar una versión Graph API admitida por Meta al momento de configurar. Registrar la URL HTTPS /whatsapp/webhook/ en Meta y suscribir el evento messages. Crear plantillas sin variables en el administrador solo tras comprobar aprobación en Meta. El servicio encolar() requiere consentimiento vigente. La interfaz de campañas y alta de envíos queda pendiente. No activar WHATSAPP_SEND_ENABLED hasta verificar credenciales, pruebas, bajas y límites. Ejecutar python manage.py migrate y collectstatic.

Cron cPanel (ejemplo, sustituir rutas reales y verificar frecuencia admitida):

    */5 * * * * /ruta/virtualenv/bin/python /ruta/CRMInteligente/manage.py procesar_whatsapp

Procesa hasta diez registros por ejecución. Los estados procesando e incierto requieren conciliación manual, no reenvío ciego. No hay sincronización automática de aprobación de plantillas, costos ni conversaciones agrupadas todavía. Las pruebas de integración real y despliegue están pendientes.

## Campañas comerciales
Ruta /campanas/. Crear borrador con plantilla activa y hasta 100 contactos autorizados. Asignar permisos view/add_campana y view_cliente al operador y view/aprobar_campana al revisor. La aprobación exige un usuario distinto del autor; genera una cola sin enviar inmediatamente. El permiso cancelar_campana anula mensajes pendientes. Los envíos en curso no pueden retirarse. Los duplicados por número se consolidan por campaña y las bajas se vuelven a comprobar. Importación Excel, límites globales de frecuencia, conciliación de webhooks, pruebas reales y despliegue siguen pendientes. Mantener WHATSAPP_SEND_ENABLED=0 hasta validar todo.

## Prospectos comerciales
Ruta /prospectos/. Permisos Django para ver, crear y modificar prospectos; view_actividad y add_actividad para historial. Incluye filtros, prioridad manual de 0 a 100, fuente, necesidad, seguimiento, importación .xlsx (2 MB / 500 filas) y plantilla descargable. Importación omite duplicados detectados por nombre/municipio, correo o teléfono, no actualiza registros existentes y nunca concede consentimiento. Conversión requiere permisos change_prospecto y add_cliente. Instalar nuevas dependencias y ejecutar migrate. La búsqueda automática en Internet, integración con cotizaciones, baja sincronizada entre módulos y pruebas de despliegue quedan pendientes. No activar envíos hasta revisión completa.

## Inteligencia artificial comercial
Ruta /inteligencia/ y enlace en detalle de prospecto. Instalar dependencias y migrar. Configurar IA_ENABLED, OPENAI_API_KEY y OPENAI_MODEL en entorno privado, verificando disponibilidad del modelo, costos y tratamiento de datos. Límite inicial de 20 solicitudes por usuario/día (incluye fallidas); máximo 1000 tokens de salida por llamada. Permisos view/add_borrador, view_prospecto y revisar_borrador según rol. Solo genera texto; no envía correos ni WhatsApp. La respuesta para análisis se introduce manualmente y anonimizada. Se envían a OpenAI datos de empresa, necesidad y contexto confirmado; no se adjuntan contactos ni credenciales de forma automática. store=False no implica ausencia de toda retención del proveedor. Revisar política de datos y presupuesto del proyecto antes de activar. Pruebas simuladas incluidas, ejecución e integración real pendientes. Mantener IA_ENABLED=0 hasta configurar y validar.

## Correo comercial (Microsoft Graph)
Ruta /correo/. Integración de solo lectura con buzón Exchange Online empresarial. El flujo client_credentials requiere aplicación de Entra ID y autorización administrativa. Restringir el acceso de aplicación a un único buzón autorizado mediante Exchange Online Application RBAC, verificando que no existan permisos globales de Entra que amplíen el acceso. Evaluar el permiso mínimo que permita obtener bodyPreview; no conceder Mail.Send ni Mail.ReadWrite. Si el correo solo está alojado en Namecheap o configurado como cuenta externa en Outlook, Graph puede no servir: verificar proveedor antes de activar. Configurar GRAPH_* en entorno privado. No publicar credenciales. Sincroniza hasta dos páginas de 50 mensajes por carpeta y últimos siete días por defecto; no garantiza cobertura completa si se supera el límite, no es sincronización delta. Guarda extractos y destinatarios, no adjuntos. El personal con view_correo puede consultar los mensajes sincronizados, asignar solo a operadores autorizados. Para vincular se requiere change_correo y view_prospecto. No sincronizar buzones personales o no autorizados. Revisar privacidad, retención y eliminación local antes de producción. El análisis IA requiere introducir contexto anonimizado y confirmar. No realiza envíos. Mantener CORREO_ENABLED=0 hasta validar permisos, ámbito y pruebas.

Cron cPanel, ejemplo con rutas por sustituir:

    0 * * * * /ruta/virtualenv/bin/python /ruta/CRMInteligente/manage.py sincronizar_correo

Pendientes: pruebas ejecutadas, OAuth real, sincronización incremental, retención, clasificación automática, respuestas/borradores en Outlook y despliegue.

## Motor de automatizaciones
Ruta /automatizaciones/. Ejecutar migraciones para crear tres tareas inactivas: WhatsApp (15 min), correo (60 min) e informe comercial (1440 min). Asignar permisos view_tarea, change_tarea, view_ejecucion y view_informediario según rol. Activar AUTOMATIZACIONES_ENABLED solo tras validar el despliegue. Cada integración conserva su interruptor independiente. En cPanel Linux, usar un único cron (no duplicar con los comandos individuales anteriores):

    */15 * * * * /ruta/virtualenv/bin/python /ruta/CRMInteligente/manage.py ejecutar_automatizaciones

Confirmar frecuencia admitida y rutas reales. El comando utiliza flock local y una reserva en base de datos; no ejecutarlo simultáneamente desde otros servidores ni programar los comandos de integración por separado. Una ejecución interrumpida queda en estado ejecutando y bloquea esa tarea; se necesita conciliación manual antes de cambiar su estado. No reintentar envíos ambiguos. Desactivar una tarea no detiene una ejecución iniciada. Los informes son instantáneas del CRM, no búsquedas externas; se actualizan por fecha local y no se distribuyen automáticamente. Las frecuencias son intervalos desde la última reserva, no horas fijas de calendario. Los informes contienen contadores agregados; no enviar por correo automáticamente. Las pruebas incluidas no han sido ejecutadas y faltan validación de concurrencia MariaDB, recuperación operativa y despliegue.

## Dashboard ejecutivo y exportaciones
Ruta /reportes/. Requiere permisos de lectura de clientes, prospectos, mensajes, campañas, correo, borradores IA y ejecuciones. Período predeterminado de 30 días, máximo 366 días. Excel con resumen y hojas por distribución; PDF con tablas y paginación. Solo datos agregados, sin direcciones de contacto ni contenido de mensajes. Los estados son actuales de registros del período, no transiciones históricas; seguimientos vencidos es una métrica global actual. Instalar reportlab y ejecutar pruebas antes de producción. No se han validado archivos renderizados ni rendimiento con volumen real.

## Entorno local Windows con PostgreSQL 17
Ver docs/LOCAL.md. Usar requirements-local.txt y .env.local.example. PostgreSQL es el motor predeterminado; SQLite solo se habilita explícitamente para pruebas aisladas con DB_ENGINE=sqlite y DEBUG=1. Para Namecheap confirmar versión PostgreSQL >=14; si se usa MariaDB configurar DB_ENGINE=mysql y DB_PORT=3306. No activar producción en un entorno de desarrollo. Cola masiva bloqueada cuando DEBUG=1 o WHATSAPP_TEST_MODE=1. Usar únicamente el comando probar_whatsapp con número propio autorizado de prueba.
