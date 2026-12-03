from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from correo_app.services import sincronizar

class Command(BaseCommand):
    help='Sincroniza extractos recientes de Outlook sin enviar mensajes.'
    def handle(self,*args,**kwargs):
        if not settings.CORREO_ENABLED:
            self.stdout.write('Correo desactivado.')
            return
        try:
            n=sincronizar()
        except Exception as exc:
            raise CommandError('Error de sincronización; revise configuración, permisos y conectividad.') from None
        self.stdout.write(f'Nuevos correos: {n}')
