from django.test import TestCase,override_settings
from django.utils import timezone
from django.core.management import call_command
from .models import Tarea,Ejecucion,InformeDiario
from .services import reservar,ejecutar,informe
from prospectos_app.models import Prospecto
from datetime import timedelta

class AutomatizacionTests(TestCase):
    def test_reserva_unica(self):
        t=Tarea.objects.get(codigo='whatsapp')
        t.activa=True
        t.save()
        self.assertIsNotNone(reservar(t.pk))
        self.assertIsNone(reservar(t.pk))
    @override_settings(WHATSAPP_SEND_ENABLED=False)
    def test_omitida(self):
        t=Tarea.objects.get(codigo='whatsapp')
        t.activa=True
        t.save()
        self.assertEqual(ejecutar(reservar(t.pk)),'omitida')
    @override_settings(AUTOMATIZACIONES_ENABLED=False)
    def test_motor_desactivado(self):
        call_command('ejecutar_automatizaciones')
        self.assertFalse(Ejecucion.objects.exists())
    def test_informe(self):
        Prospecto.objects.create(nombre='Prueba',proximo_contacto=timezone.localdate()-timedelta(days=1))
        informe()
        informe()
        self.assertEqual(InformeDiario.objects.count(),1)
        self.assertEqual(InformeDiario.objects.get().datos['seguimientos_vencidos'],1)
