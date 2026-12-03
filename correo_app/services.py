import json
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from datetime import timedelta
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.db import transaction
from prospectos_app.models import Prospecto
from .models import Correo

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def _json(request):
    with build_opener(NoRedirect()).open(request,timeout=25) as response:
        return json.loads(response.read(5*1024*1024))

def token():
    if not settings.CORREO_ENABLED:
        raise ValidationError('Correo desactivado.')
    import uuid
    try:
        tenant=str(uuid.UUID(settings.GRAPH_TENANT_ID))
        client=str(uuid.UUID(settings.GRAPH_CLIENT_ID))
    except ValueError as exc:
        raise ValidationError('Configure identificadores válidos de Entra ID.') from exc
    if not settings.GRAPH_CLIENT_SECRET or not settings.GRAPH_MAILBOX:
        raise ValidationError('Configuración Graph incompleta.')
    data=urlencode({'client_id':client,'client_secret':settings.GRAPH_CLIENT_SECRET,'scope':'https://graph.microsoft.com/.default','grant_type':'client_credentials'}).encode()
    return _json(Request(f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token',data=data,headers={'Content-Type':'application/x-www-form-urlencoded'},method='POST'))['access_token']

def graph_get(url, access):
    parsed=urlsplit(url)
    if parsed.scheme!='https' or parsed.netloc!='graph.microsoft.com' or not parsed.path.startswith('/v1.0/'):
        raise ValidationError('URL de Graph no autorizada.')
    return _json(Request(url,headers={'Authorization':'Bearer '+access,'Prefer':'IdType="ImmutableId"','Accept':'application/json'}))

def direccion(value):
    return str((value or {}).get('emailAddress',{}).get('address','')).strip().lower()[:254]

@transaction.atomic
def guardar(item, carpeta):
    fecha=parse_datetime(item.get('sentDateTime' if carpeta=='sentitems' else 'receivedDateTime',''))
    if not fecha or not item.get('id'):
        return False
    remitente=direccion(item.get('from'))
    destinatarios=[direccion(x) for x in item.get('toRecipients',[])][:100]
    candidatos=destinatarios if carpeta=='sentitems' else [remitente]
    candidatos=[x for x in candidatos if x and x!=settings.GRAPH_MAILBOX.lower()]
    from django.db.models import Q
    q=Q(pk__in=[])
    for address in candidatos:
        q |= Q(correo__iexact=address)
    ids=list(Prospecto.objects.filter(q).values_list('pk',flat=True)[:2])
    c, nuevo=Correo.objects.get_or_create(graph_id=item['id'],defaults={'fecha':fecha,'carpeta':carpeta})
    c.carpeta=carpeta
    c.fecha=fecha
    c.asunto=str(item.get('subject') or '')[:500]
    c.remitente=remitente
    c.destinatarios=destinatarios
    c.conversacion=str(item.get('conversationId') or '')[:255]
    c.extracto=str(item.get('bodyPreview') or '')[:2000]
    if nuevo and len(ids)==1:
        c.prospecto_id=ids[0]
    c.save()
    return nuevo

def sincronizar():
    access=token()
    mailbox=quote(settings.GRAPH_MAILBOX,safe='')
    desde=(timezone.now()-timedelta(days=settings.GRAPH_LOOKBACK_DAYS)).strftime('%Y-%m-%dT%H:%M:%SZ')
    total=0
    for carpeta in ('inbox','sentitems','junkemail'):
        campo='sentDateTime' if carpeta=='sentitems' else 'receivedDateTime'
        query=urlencode({'$select':'id,conversationId,subject,from,toRecipients,bodyPreview,receivedDateTime,sentDateTime','$filter':f'{campo} ge {desde}','$orderby':f'{campo} desc','$top':50})
        url=f'https://graph.microsoft.com/v1.0/users/{mailbox}/mailFolders/{carpeta}/messages?{query}'
        for _ in range(settings.GRAPH_MAX_PAGES):
            data=graph_get(url,access)
            for item in data.get('value',[]):
                total+=int(guardar(item,carpeta))
            url=data.get('@odata.nextLink')
            if not url: break
    return total
