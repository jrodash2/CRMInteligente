import json
import re
from urllib.request import Request, urlopen
from django.conf import settings
from django.core.exceptions import ValidationError
from .models import Mensaje

def encolar(cliente, plantilla, programado):
    if not cliente.permite_whatsapp or not plantilla.activa:
        raise ValidationError('Se requiere autorización vigente y plantilla aprobada.')
    if not re.fullmatch(r'\+[1-9]\d{7,14}', cliente.telefono):
        raise ValidationError('Número inválido.')
    if cliente.consentimiento_whatsapp > __import__('django.utils.timezone', fromlist=['now']).now():
        raise ValidationError('Fecha de autorización inválida.')
    return Mensaje.objects.create(cliente=cliente, plantilla=plantilla, numero=cliente.telefono, programado=programado)

def enviar_plantilla(mensaje):
    if not settings.WHATSAPP_SEND_ENABLED:
        raise RuntimeError('Envíos desactivados')
    version = settings.WHATSAPP_API_VERSION
    phone = settings.WHATSAPP_PHONE_ID
    if not re.fullmatch(r'v\d+\.\d+', version) or not phone.isdigit() or not settings.WHATSAPP_TOKEN:
        raise RuntimeError('Configuración Meta incompleta')
    payload = {'messaging_product':'whatsapp','to':mensaje.numero.lstrip('+'),'type':'template','template':{'name':mensaje.plantilla.nombre,'language':{'code':mensaje.plantilla.idioma}}}
    req = Request(f'https://graph.facebook.com/{version}/{phone}/messages', data=json.dumps(payload).encode(), headers={'Authorization':'Bearer '+settings.WHATSAPP_TOKEN,'Content-Type':'application/json'}, method='POST')
    with urlopen(req, timeout=20) as response:
        data = json.load(response)
    return data['messages'][0]['id']
