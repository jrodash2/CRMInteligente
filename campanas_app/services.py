import re
from django.core.exceptions import ValidationError, PermissionDenied
from django.db import transaction
from django.utils import timezone
from clientes_app.models import Cliente
from whatsapp_app.models import Mensaje, Plantilla
from .models import Campana

MAX_DESTINATARIOS = 100

def elegibles():
    return Cliente.objects.filter(consentimiento_whatsapp__isnull=False, consentimiento_whatsapp__lte=timezone.now(), baja_whatsapp__isnull=True).exclude(telefono='').exclude(evidencia_consentimiento='').order_by('nombre','pk')

@transaction.atomic
def aprobar(pk, usuario):
    if not usuario.has_perm('campanas_app.aprobar_campana'):
        raise PermissionDenied
    c = Campana.objects.select_for_update().get(pk=pk)
    if c.estado != 'borrador':
        raise ValidationError('La campaña ya fue procesada.')
    if c.creado_por_id == usuario.pk:
        raise ValidationError('Debe aprobar otro usuario autorizado.')
    p = Plantilla.objects.select_for_update().get(pk=c.plantilla_id)
    if not p.activa:
        raise ValidationError('La plantilla no está activa.')
    seleccion = list(c.destinatarios.select_for_update().order_by('pk')[:MAX_DESTINATARIOS+1])
    if not seleccion or len(seleccion) > MAX_DESTINATARIOS:
        raise ValidationError('Seleccione entre 1 y 100 destinatarios.')
    numeros = set()
    filas = []
    ahora = timezone.now()
    for cliente in seleccion:
        if not cliente.permite_whatsapp or cliente.consentimiento_whatsapp > ahora or not re.fullmatch(r'\+[1-9]\d{7,14}',cliente.telefono):
            raise ValidationError('Hay destinatarios sin autorización válida. Cree una nueva campaña con contactos elegibles.')
        if cliente.telefono in numeros:
            continue
        # Una baja asociada al mismo número impide utilizar un registro duplicado.
        if Cliente.objects.filter(telefono=cliente.telefono,baja_whatsapp__isnull=False).exists():
            raise ValidationError('Hay un número con baja registrada.')
        numeros.add(cliente.telefono)
        filas.append(Mensaje(campana=c,cliente=cliente,plantilla=p,numero=cliente.telefono,programado=max(c.programado,ahora)))
    Mensaje.objects.bulk_create(filas)
    c.estado = 'aprobada'
    c.aprobado_por = usuario
    c.aprobado_en = ahora
    c.save(update_fields=['estado','aprobado_por','aprobado_en'])
    return len(filas)

@transaction.atomic
def cancelar(pk, usuario):
    if not usuario.has_perm('campanas_app.cancelar_campana'):
        raise PermissionDenied
    c = Campana.objects.select_for_update().get(pk=pk)
    if c.estado == 'cancelada':
        return 0
    c.estado = 'cancelada'
    c.save(update_fields=['estado'])
    return c.mensajes.filter(estado='pendiente').update(estado='cancelado',actualizado=timezone.now())
