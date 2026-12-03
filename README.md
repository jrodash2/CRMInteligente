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
Con DEBUG=1 y sin DB_NAME, ejecutar `python manage.py test` y `python manage.py check`.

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
