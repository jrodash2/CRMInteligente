from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from urllib.error import HTTPError
from whatsapp_app.models import Mensaje
from whatsapp_app.services import enviar_plantilla

class Command(BaseCommand):
    help = 'Procesa mensajes autorizados; no reintenta entregas ambiguas.'
    def handle(self, *args, **options):
        if not settings.WHATSAPP_SEND_ENABLED:
            self.stdout.write('Envíos desactivados.')
            return
        ids = list(Mensaje.objects.filter(estado='pendiente', direccion='saliente', programado__lte=timezone.now()).order_by('programado','pk').values_list('pk',flat=True)[:10])
        for pk in ids:
            with transaction.atomic():
                m = Mensaje.objects.select_for_update().get(pk=pk)
                if m.estado != 'pendiente':
                    continue
                c, p = m.cliente, m.plantilla
                if not c or not p or not p.activa or not c.permite_whatsapp or c.telefono != m.numero or c.consentimiento_whatsapp > timezone.now():
                    m.estado = 'cancelado'
                    m.save(update_fields=['estado','actualizado'])
                    continue
                m.estado = 'procesando'
                m.save(update_fields=['estado','actualizado'])
            try:
                meta_id = enviar_plantilla(m)
                Mensaje.objects.filter(pk=pk,estado='procesando').update(meta_id=meta_id,estado='aceptado',actualizado=timezone.now())
            except HTTPError as exc:
                estado = 'failed' if 400 <= exc.code < 500 and exc.code != 429 else 'incierto'
                Mensaje.objects.filter(pk=pk,estado='procesando').update(estado=estado,error=f'HTTP {exc.code}',actualizado=timezone.now())
            except Exception:
                Mensaje.objects.filter(pk=pk,estado='procesando').update(estado='incierto',error='Revisar en Meta antes de reenviar',actualizado=timezone.now())
