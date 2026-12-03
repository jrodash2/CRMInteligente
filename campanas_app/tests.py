from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from clientes_app.models import Cliente
from whatsapp_app.models import Plantilla
from .models import Campana
from .services import aprobar,cancelar

class CampanaTests(TestCase):
    def setUp(self):
        U = get_user_model()
        self.autor = U.objects.create_user('autor')
        self.revisor = U.objects.create_user('revisor')
        for u in (self.autor,self.revisor):
            u.user_permissions.add(*Permission.objects.filter(codename__in=['aprobar_campana','cancelar_campana']))
        self.p = Plantilla.objects.create(nombre='prueba',activa=True)
        self.cliente = Cliente.objects.create(nombre='Prueba',telefono='+50212345678',consentimiento_whatsapp=timezone.now(),evidencia_consentimiento='Autorización de prueba')
        self.c = Campana.objects.create(nombre='Prueba',plantilla=self.p,creado_por=self.autor)
        self.c.destinatarios.add(self.cliente)
    def test_aprobacion_y_cancelacion(self):
        self.assertEqual(aprobar(self.c.pk,self.revisor),1)
        with self.assertRaises(ValidationError):
            aprobar(self.c.pk,self.revisor)
        self.assertEqual(cancelar(self.c.pk,self.revisor),1)
        self.assertEqual(self.c.mensajes.get().estado,'cancelado')
    def test_no_autoaprobacion(self):
        with self.assertRaises(ValidationError):
            aprobar(self.c.pk,self.autor)
    def test_baja_impide_aprobacion(self):
        self.cliente.baja_whatsapp = timezone.now()
        self.cliente.save()
        with self.assertRaises(ValidationError):
            aprobar(self.c.pk,self.revisor)
        self.assertFalse(self.c.mensajes.exists())
