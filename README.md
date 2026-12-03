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
