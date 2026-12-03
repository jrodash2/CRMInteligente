from datetime import timedelta
from io import StringIO
from django.conf import settings
from django.core.management import call_command
from django.db import transaction
from django.db.models import Count
from django.utils import timezone
from prospectos_app.models import Prospecto
from clientes_app.models import Cliente
from whatsapp_app.models import Mensaje
from campanas_app.models import Campana
from correo_app.models import Correo
from .models import Tarea,Ejecucion,InformeDiario

MIN_INTERVALOS={'whatsapp':15,'correo':60,'informe':1440}

def informe():
    hoy=timezone.localdate()
    activos=Prospecto.objects.exclude(estado__in=['ganado','perdido','baja'])
    datos={
        'prospectos':Prospecto.objects.count(),
        'clientes':Cliente.objects.count(),
        'seguimientos_vencidos':activos.filter(proximo_contacto__lt=hoy).count(),
        'seguimientos_hoy':activos.filter(proximo_contacto=hoy).count(),
        'prospectos_por_estado':dict(Prospecto.objects.values_list('estado').annotate(n=Count('pk'))),
        'whatsapp_por_estado':dict(Mensaje.objects.filter(direccion='saliente',creado__date=hoy).values_list('estado').annotate(n=Count('pk'))),
        'campanas_aprobadas':Campana.objects.filter(estado='aprobada').count(),
        'correos_fecha_hoy':Correo.objects.filter(fecha__date=hoy).count(),
    }
    InformeDiario.objects.update_or_create(fecha=hoy,defaults={'datos':datos})
    return 'Informe diario actualizado.'

@transaction.atomic
def reservar(pk):
    ahora=timezone.now()
    t=Tarea.objects.select_for_update().get(pk=pk)
    if not t.activa or t.proxima>ahora or t.codigo not in MIN_INTERVALOS:
        return None
    # No recuperar automáticamente una ejecución ambigua.
    if t.ejecuciones.filter(estado='ejecutando').exists():
        return None
    r=Ejecucion.objects.create(tarea=t)
    t.proxima=ahora+timedelta(minutes=max(MIN_INTERVALOS[t.codigo],t.intervalo_minutos))
    t.save(update_fields=['proxima'])
    return r

def ejecutar(r):
    codigo=r.tarea.codigo
    estado='correcta'
    try:
        if not Tarea.objects.filter(pk=r.tarea_id,activa=True).exists():
            estado,resumen='omitida','Tarea desactivada.'
        elif codigo=='whatsapp' and not settings.WHATSAPP_SEND_ENABLED:
            estado,resumen='omitida','Envíos WhatsApp desactivados.'
        elif codigo=='correo' and not settings.CORREO_ENABLED:
            estado,resumen='omitida','Sincronización de correo desactivada.'
        elif codigo=='informe':
            resumen=informe()
        elif codigo in ('whatsapp','correo'):
            salida=StringIO()
            call_command({'whatsapp':'procesar_whatsapp','correo':'sincronizar_correo'}[codigo],stdout=salida)
            resumen=salida.getvalue()[:1000] or 'Proceso finalizado; consulte estados individuales.'
        else:
            estado,resumen='error','Tarea desconocida.'
    except Exception:
        estado,resumen='error','Error de ejecución. Revise configuración y registros de los módulos.'
    with transaction.atomic():
        r.estado=estado
        r.resumen=resumen
        r.fin=timezone.now()
        r.save(update_fields=['estado','resumen','fin'])
        Tarea.objects.filter(pk=r.tarea_id).update(ultima=r.fin)
    return estado
