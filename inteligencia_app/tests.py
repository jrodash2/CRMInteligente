from unittest.mock import patch, MagicMock
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase,override_settings
from prospectos_app.models import Prospecto
from .services import solicitar

class IATests(TestCase):
    def setUp(self):
        self.u=get_user_model().objects.create_user('operador')
        self.p=Prospecto.objects.create(nombre='Empresa de prueba')
    @override_settings(IA_ENABLED=False)
    def test_desactivada(self):
        with self.assertRaises(ValidationError):
            solicitar(self.p,self.u,'correo')
    @override_settings(IA_ENABLED=True,OPENAI_API_KEY='fake',OPENAI_MODEL='test',IA_DAILY_LIMIT=1)
    @patch('openai.OpenAI')
    def test_generar_y_limitar(self,api):
        r=MagicMock()
        r.output_text='Borrador de prueba'
        r.usage.input_tokens=30
        r.usage.output_tokens=20
        api.return_value.__enter__.return_value.responses.create.return_value=r
        b=solicitar(self.p,self.u,'correo')
        self.assertEqual(b.estado,'borrador')
        self.assertEqual(b.tokens_salida,20)
        with self.assertRaises(ValidationError):
            solicitar(self.p,self.u,'correo')
    @override_settings(IA_ENABLED=True,OPENAI_API_KEY='fake',OPENAI_MODEL='test',IA_DAILY_LIMIT=10)
    def test_baja(self):
        self.p.estado='baja'
        self.p.save()
        with self.assertRaises(ValidationError):
            solicitar(self.p,self.u,'whatsapp')
