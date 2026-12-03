import hashlib,hmac,json
from unittest.mock import patch
from django.test import TestCase,override_settings
from django.urls import reverse
from django.utils import timezone
from clientes_app.models import Cliente
from .models import Plantilla,Mensaje
from .services import enviar_plantilla

@override_settings(WHATSAPP_SEND_ENABLED=True,WHATSAPP_TEST_MODE=True,WHATSAPP_TEST_RECIPIENTS=['+50212345678'],WHATSAPP_PHONE_ID='123',WHATSAPP_API_VERSION='v1.0',WHATSAPP_TOKEN='fake',WHATSAPP_VERIFY_TOKEN='verify-test',WHATSAPP_APP_SECRET='secret-test')
class WhatsAppTests(TestCase):
    def setUp(self):
        self.c=Cliente.objects.create(nombre='Prueba',telefono='+50212345678',consentimiento_whatsapp=timezone.now(),evidencia_consentimiento='Autorización de prueba')
        self.p=Plantilla.objects.create(nombre='hello_world',idioma='en_US',activa=True)
    @patch('whatsapp_app.services.urlopen')
    def test_destino_fuera_de_lista(self,http):
        m=Mensaje(cliente=self.c,plantilla=self.p,numero='+50287654321')
        with self.assertRaises(RuntimeError): enviar_plantilla(m)
        http.assert_not_called()
    def test_verificacion(self):
        r=self.client.get(reverse('whatsapp_webhook'),{'hub.mode':'subscribe','hub.verify_token':'verify-test','hub.challenge':'12345'})
        self.assertEqual(r.content,b'12345')
    def test_firma_y_baja(self):
        body=json.dumps({'entry':[{'changes':[{'value':{'metadata':{'phone_number_id':'123'},'messages':[{'id':'demo','from':'50212345678','type':'text','text':{'body':'BAJA'}}]}}]}]}).encode()
        url=reverse('whatsapp_webhook')
        self.assertEqual(self.client.post(url,body,content_type='application/json').status_code,403)
        firma='sha256='+hmac.new(b'secret-test',body,hashlib.sha256).hexdigest()
        for _ in range(2):
            self.assertEqual(self.client.post(url,body,content_type='application/json',HTTP_X_HUB_SIGNATURE_256=firma).status_code,200)
        self.assertEqual(Mensaje.objects.filter(meta_id='demo').count(),1)
        self.c.refresh_from_db()
        self.assertFalse(self.c.permite_whatsapp)
