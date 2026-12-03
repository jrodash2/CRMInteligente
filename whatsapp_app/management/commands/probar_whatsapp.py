from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from clientes_app.models import Cliente
from whatsapp_app.models import Plantilla, Mensaje
from whatsapp_app.services import encolar, enviar_plantilla

class Command(BaseCommand):
    help = 'Envía una única plantilla de prueba a un número autorizado explícitamente.'
    def add_arguments(self,parser):
        parser.add_argument('--numero',required=True)
        parser.add_argument('--plantilla',default='hello_world')
        parser.add_argument('--idioma',default='en_US')
        parser.add_argument('--confirmar',action='store_true')
    def handle(self,*args,**options):
        n=options['numero']
        if not settings.DEBUG or not settings.WHATSAPP_TEST_MODE or not settings.WHATSAPP_SEND_ENABLED:
            raise CommandError('Disponible solo en modo local de prueba con envíos habilitados.')
        if not options['confirmar'] or n not in settings.WHATSAPP_TEST_RECIPIENTS:
            raise CommandError('Confirme el envío a un número incluido en la lista de prueba.')
        clientes=list(Cliente.objects.filter(telefono=n)[:2])
        if len(clientes)!=1 or not clientes[0].permite_whatsapp:
            raise CommandError('Registre un único cliente de prueba y su autorización.')
        p=Plantilla.objects.filter(nombre=options['plantilla'],idioma=options['idioma'],activa=True).first()
        if not p:
            raise CommandError('Registre y active la plantilla de prueba en el administrador.')
        m=encolar(clientes[0],p,timezone.now())
        m.estado='procesando'
        m.save(update_fields=['estado','actualizado'])
        try:
            m.meta_id=enviar_plantilla(m)
            m.estado='aceptado'
        except Exception:
            m.estado='incierto'
            m.error='Verifique el resultado en Meta antes de repetir.'
            m.save(update_fields=['estado','error','actualizado'])
            raise CommandError(m.error) from None
        m.save(update_fields=['estado','meta_id','actualizado'])
        self.stdout.write(self.style.SUCCESS(f'Mensaje aceptado por Meta. Registro local {m.pk}.'))
