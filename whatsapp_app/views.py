import hashlib
import hmac
import json
from django.conf import settings
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.http import HttpResponse, HttpResponseForbidden, HttpResponseBadRequest
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from clientes_app.models import Cliente
from .models import Mensaje

@login_required
@permission_required('whatsapp_app.view_mensaje', raise_exception=True)
def historial(request):
    mensajes = Mensaje.objects.select_related('cliente','plantilla').order_by('-creado')
    return render(request,'whatsapp/historial.html',{'page':Paginator(mensajes,25).get_page(request.GET.get('page')),'enabled':settings.WHATSAPP_SEND_ENABLED})

@csrf_exempt
@require_http_methods(['GET','POST'])
def webhook(request):
    if request.method == 'GET':
        token = settings.WHATSAPP_VERIFY_TOKEN
        if token and request.GET.get('hub.mode') == 'subscribe' and hmac.compare_digest(request.GET.get('hub.verify_token',''),token):
            return HttpResponse(request.GET.get('hub.challenge',''),content_type='text/plain')
        return HttpResponseForbidden()
    secret = settings.WHATSAPP_APP_SECRET
    if not secret or not settings.WHATSAPP_PHONE_ID:
        return HttpResponseForbidden()
    expected = 'sha256=' + hmac.new(secret.encode(),request.body,hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected,request.headers.get('X-Hub-Signature-256','')):
        return HttpResponseForbidden()
    try:
        data = json.loads(request.body)
        for entry in data.get('entry',[]):
            for change in entry.get('changes',[]):
                value = change.get('value',{})
                if str(value.get('metadata',{}).get('phone_number_id','')) != settings.WHATSAPP_PHONE_ID:
                    continue
                for item in value.get('messages',[]):
                    numero = '+' + item['from']
                    texto = item.get('text',{}).get('body','') if item.get('type') == 'text' else ''
                    clientes = Cliente.objects.filter(telefono=numero)
                    c = clientes.first() if clientes.count() == 1 else None
                    _, creado = Mensaje.objects.get_or_create(meta_id=item['id'],defaults={'cliente':c,'numero':numero,'direccion':'entrante','estado':'recibido','texto':texto[:16000]})
                    if creado and texto.strip().casefold() in {'stop','baja','cancelar','no más','no mas','salir','desuscribir'}:
                        clientes.update(baja_whatsapp=timezone.now())
                for status in value.get('statuses',[]):
                    anteriores = {'sent':['aceptado'],'delivered':['aceptado','sent'],'read':['aceptado','sent','delivered'],'failed':['aceptado','sent']}
                    estado = status.get('status')
                    if estado in anteriores:
                        Mensaje.objects.filter(meta_id=status['id'],direccion='saliente',estado__in=anteriores[estado]).update(estado=estado,actualizado=timezone.now())
    except (ValueError, KeyError, TypeError, AttributeError):
        return HttpResponseBadRequest()
    return HttpResponse('OK')
