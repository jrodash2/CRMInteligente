# Desarrollo local — Windows y PostgreSQL 17

1. Instale Python 3.12, Git y PostgreSQL 17 con pgAdmin.
2. Desde pgAdmin, conectado como administrador de su instancia local, ejecute por separado:

    CREATE ROLE crm_local LOGIN CREATEDB PASSWORD 'REEMPLAZAR_CON_CLAVE_LOCAL';

    CREATE DATABASE crm_inteligente OWNER crm_local;

CREATEDB permite que Django cree su base temporal de pruebas. No otorgar este permiso al usuario de producción.

3. Desde PowerShell:

    git clone https://github.com/jrodash2/CRMInteligente.git
    cd CRMInteligente
    powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup-local.ps1

La primera ejecución crea .env si no existe y solicita configurar DB_PASSWORD. Edite .env con la clave local (entre comillas si es necesario). Vuelva a ejecutar el script. No suba .env ni contraseñas al repositorio. Si ya existe un entorno, use git pull y revise .env sin sobrescribir sus valores. El script instala dependencias, migra, comprueba migraciones y ejecuta pruebas.

    .\.venv\Scripts\python.exe manage.py createsuperuser
    .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000

Abra http://127.0.0.1:8000/. No ejecutar el motor de automatizaciones Linux en Windows.

## WhatsApp en local

Use exclusivamente el número de prueba de Meta. Entre en https://developers.facebook.com/apps/ y cree o seleccione una aplicación con WhatsApp. En la configuración de API obtenga la versión Graph que muestra Meta, Phone Number ID del número de prueba y token temporal. Añada su teléfono receptor y verifíquelo en Meta. Configure en .env, nunca en GitHub:

    WHATSAPP_SEND_ENABLED=0
    WHATSAPP_TEST_MODE=1
    WHATSAPP_TEST_RECIPIENTS=+502XXXXXXXX
    WHATSAPP_API_VERSION=
    WHATSAPP_PHONE_ID=
    WHATSAPP_TOKEN=
    WHATSAPP_VERIFY_TOKEN=
    WHATSAPP_APP_SECRET=

Use un token de verificación aleatorio propio y el App Secret que proporciona Meta. En el administrador Django registre su propio teléfono como cliente, su autorización expresa y una plantilla activa hello_world / en_US si Meta la ofrece. Después de confirmar los datos, habilite WHATSAPP_SEND_ENABLED=1 para una prueba individual y ejecute:

    .\.venv\Scripts\python.exe manage.py probar_whatsapp --numero +502XXXXXXXX --confirmar

El comando exige DEBUG, modo de prueba, autorización del contacto y lista explícita de destinatarios. No ejecuta campañas masivas. No repetir envíos inciertos hasta comprobar Meta. Desactivar envíos después de la prueba. El token temporal caduca.

## Webhook

Para recibir notificaciones de Meta es necesario un endpoint HTTPS público. No exponer runserver con DEBUG ni las rutas de administrador/login a Internet. Primero ejecute pruebas unitarias de firma, verificación y bajas. Después configure un proxy/túnel temporal que publique exclusivamente /whatsapp/webhook/ y rechace el resto, con Django configurado para no exponer depuración a través del proxy. Añada solo el host exacto del túnel a ALLOWED_HOSTS, registre callback HTTPS y token de verificación en Meta y suscriba messages. Retire el túnel al terminar. No se ha configurado aún ese proxy; requiere validación antes de uso.

## Antes del despliegue

Validar pruebas locales, migraciones, envío individual, recepción firmada, estados y bajas, seguridad, compatibilidad de PostgreSQL de producción y pruebas con datos ficticios. No habilitar campañas reales. Namecheap anuncia PostgreSQL 10.23 para planes compartidos compatibles, mientras Django 5.2 requiere 14+. Confirmar versión de la instancia; no degradar Django para acomodarla.
