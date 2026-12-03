import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')
SECRET_KEY = os.environ['SECRET_KEY']
DEBUG = os.getenv('DEBUG', '0') == '1'
ALLOWED_HOSTS = [x.strip() for x in os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',') if x.strip()]
CSRF_TRUSTED_ORIGINS = [x.strip() for x in os.getenv('CSRF_TRUSTED_ORIGINS', '').split(',') if x.strip()]
INSTALLED_APPS = ['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','clientes_app','whatsapp_app','campanas_app','prospectos_app','inteligencia_app','correo_app','automatizaciones_app','reportes_app']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF = 'crm_project.urls'
TEMPLATES = [{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR / 'templates'],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
WSGI_APPLICATION = 'crm_project.wsgi.application'
DB_ENGINE = os.getenv('DB_ENGINE','postgresql')
if os.getenv('DB_NAME') and DB_ENGINE == 'postgresql':
    DATABASES = {'default':{'ENGINE':'django.db.backends.postgresql','NAME':os.environ['DB_NAME'],'USER':os.environ['DB_USER'],'PASSWORD':os.environ['DB_PASSWORD'],'HOST':os.getenv('DB_HOST','127.0.0.1'),'PORT':os.getenv('DB_PORT','5432')}}
elif os.getenv('DB_NAME') and DB_ENGINE == 'mysql':
    DATABASES = {'default':{'ENGINE':'django.db.backends.mysql','NAME':os.environ['DB_NAME'],'USER':os.environ['DB_USER'],'PASSWORD':os.environ['DB_PASSWORD'],'HOST':os.getenv('DB_HOST','localhost'),'PORT':os.getenv('DB_PORT','3306'),'OPTIONS':{'charset':'utf8mb4'}}}
elif DEBUG and DB_ENGINE == 'sqlite':
    DATABASES = {'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR / 'db.sqlite3'}}
else:
    raise RuntimeError('Configure DB_ENGINE y credenciales de la base de datos')
AUTH_PASSWORD_VALIDATORS = [{'NAME':'django.contrib.auth.password_validation.' + name} for name in ['UserAttributeSimilarityValidator','MinimumLengthValidator','CommonPasswordValidator','NumericPasswordValidator']]
LANGUAGE_CODE = 'es-gt'
TIME_ZONE = 'America/Guatemala'
USE_I18N = True
USE_TZ = True
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_SSL_REDIRECT = not DEBUG

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'login'

# Meta WhatsApp Cloud API: disabled until verified.
WHATSAPP_SEND_ENABLED = os.getenv('WHATSAPP_SEND_ENABLED','0') == '1'
WHATSAPP_API_VERSION = os.getenv('WHATSAPP_API_VERSION','')
WHATSAPP_PHONE_ID = os.getenv('WHATSAPP_PHONE_ID','')
WHATSAPP_TOKEN = os.getenv('WHATSAPP_TOKEN','')
WHATSAPP_VERIFY_TOKEN = os.getenv('WHATSAPP_VERIFY_TOKEN','')
WHATSAPP_APP_SECRET = os.getenv('WHATSAPP_APP_SECRET','')

# OpenAI commercial drafting (opt-in).
IA_ENABLED = os.getenv('IA_ENABLED','0') == '1'
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY','')
OPENAI_MODEL = os.getenv('OPENAI_MODEL','')
IA_DAILY_LIMIT = max(1,min(100,int(os.getenv('IA_DAILY_LIMIT','20'))))

# Microsoft Graph mailbox synchronization, disabled by default.
CORREO_ENABLED = os.getenv('CORREO_ENABLED','0') == '1'
GRAPH_TENANT_ID = os.getenv('GRAPH_TENANT_ID','')
GRAPH_CLIENT_ID = os.getenv('GRAPH_CLIENT_ID','')
GRAPH_CLIENT_SECRET = os.getenv('GRAPH_CLIENT_SECRET','')
GRAPH_MAILBOX = os.getenv('GRAPH_MAILBOX','')
GRAPH_LOOKBACK_DAYS = max(1,min(90,int(os.getenv('GRAPH_LOOKBACK_DAYS','7'))))
GRAPH_MAX_PAGES = max(1,min(10,int(os.getenv('GRAPH_MAX_PAGES','2'))))

# Central scheduler (Linux/cPanel).
AUTOMATIZACIONES_ENABLED = os.getenv('AUTOMATIZACIONES_ENABLED','0') == '1'

WHATSAPP_TEST_MODE = os.getenv('WHATSAPP_TEST_MODE','1') == '1'
WHATSAPP_TEST_RECIPIENTS = [x.strip() for x in os.getenv('WHATSAPP_TEST_RECIPIENTS','').split(',') if x.strip()]
