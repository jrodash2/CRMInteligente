from unittest.mock import patch
from django.test import TestCase,override_settings
from django.core.exceptions import ValidationError
from prospectos_app.models import Prospecto
from .models import Correo
from .services import guardar,token,graph_get

class CorreoTests(TestCase):
    @override_settings(CORREO_ENABLED=False)
    def test_desactivado(self):
        with self.assertRaises(ValidationError): token()
    def test_url_externa(self):
        with self.assertRaises(ValidationError): graph_get('https://example.com/v1.0/messages','fake')
    @override_settings(GRAPH_MAILBOX='crm@example.com')
    def test_deduplicacion(self):
        p=Prospecto.objects.create(nombre='Empresa',correo='ventas@example.com')
        item={'id':'test-1','subject':'Consulta','receivedDateTime':'2026-01-01T12:00:00Z','from':{'emailAddress':{'address':'ventas@example.com'}}}
        self.assertTrue(guardar(item,'inbox'))
        self.assertFalse(guardar(item,'inbox'))
        self.assertEqual(Correo.objects.count(),1)
        self.assertEqual(Correo.objects.get().prospecto,p)
