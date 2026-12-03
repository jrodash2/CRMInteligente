from datetime import datetime,time,timedelta
from django.db.models import Count
from django.utils import timezone
from clientes_app.models import Cliente
from prospectos_app.models import Prospecto
from whatsapp_app.models import Mensaje
from campanas_app.models import Campana
from correo_app.models import Correo
from inteligencia_app.models import Borrador
from automatizaciones_app.models import Ejecucion

PERMISOS=('clientes_app.view_cliente','prospectos_app.view_prospecto','whatsapp_app.view_mensaje','campanas_app.view_campana','correo_app.view_correo','inteligencia_app.view_borrador','automatizaciones_app.view_ejecucion')

def resumen(inicio,fin):
    tz=timezone.get_current_timezone()
    a=timezone.make_aware(datetime.combine(inicio,time.min),tz)
    b=timezone.make_aware(datetime.combine(fin+timedelta(days=1),time.min),tz)
    def periodo(qs,campo):
        return qs.filter(**{campo+'__gte':a,campo+'__lt':b})
    clientes=periodo(Cliente.objects.all(),'creado')
    prospectos=periodo(Prospecto.objects.all(),'creado')
    mensajes=periodo(Mensaje.objects.filter(direccion='saliente'),'creado')
    campanas=periodo(Campana.objects.all(),'creado')
    correos=periodo(Correo.objects.all(),'fecha')
    ia=periodo(Borrador.objects.all(),'creado')
    ejecuciones=periodo(Ejecucion.objects.all(),'inicio')
    activos=Prospecto.objects.exclude(estado__in=['ganado','perdido','baja'])
    indicadores=[
        ('Clientes registrados',clientes.count()),
        ('Prospectos registrados',prospectos.count()),
        ('Prospectos ganados (estado actual)',prospectos.filter(estado='ganado').count()),
        ('Mensajes salientes creados',mensajes.count()),
        ('Campañas creadas',campanas.count()),
        ('Correos sincronizados del período',correos.count()),
        ('Solicitudes de IA',ia.count()),
        ('Ejecuciones de tareas',ejecuciones.count()),
        ('Seguimientos vencidos (hoy, global)',activos.filter(proximo_contacto__lt=timezone.localdate()).count()),
    ]
    def distribucion(qs,campo):
        return [(k or 'Sin clasificar',n) for k,n in qs.values_list(campo).annotate(n=Count('pk')).order_by('-n',campo)]
    return {'indicadores':indicadores,'secciones':[
        ('Prospectos por estado actual',distribucion(prospectos,'estado')),
        ('Prospectos por tipo',distribucion(prospectos,'tipo')),
        ('Prospectos por departamento',distribucion(prospectos,'departamento')),
        ('WhatsApp por estado actual',distribucion(mensajes,'estado')),
        ('Campañas por estado actual',distribucion(campanas,'estado')),
        ('Correo por carpeta actual',distribucion(correos,'carpeta')),
        ('Automatizaciones por estado actual',distribucion(ejecuciones,'estado')),
    ]}
