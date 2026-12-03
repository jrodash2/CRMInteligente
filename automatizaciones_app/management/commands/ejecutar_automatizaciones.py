from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone
from automatizaciones_app.models import Tarea
from automatizaciones_app.services import reservar,ejecutar

class Command(BaseCommand):
    help='Ejecuta tareas habilitadas y vencidas sin comandos arbitrarios.'
    def handle(self,*args,**options):
        if not settings.AUTOMATIZACIONES_ENABLED:
            self.stdout.write('Automatizaciones desactivadas.')
            return
        # Exclusión mutua local en Linux; todos los cron deben usar este comando.
        import fcntl
        lock_path=settings.BASE_DIR/'.automatizaciones.lock'
        with open(lock_path,'a') as lock:
            try:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:
                self.stdout.write('Otra ejecución está activa.')
                return
            for pk in Tarea.objects.filter(activa=True,proxima__lte=timezone.now()).order_by('proxima','pk').values_list('pk',flat=True):
                r=reservar(pk)
                if r:
                    self.stdout.write(f'{r.tarea.codigo}: {ejecutar(r)}')
