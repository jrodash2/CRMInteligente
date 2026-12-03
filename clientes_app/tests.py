from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Cliente

class ClienteTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='operador', password='test-password-123')
        self.cliente = Cliente.objects.create(nombre='Ejemplo', telefono='+50212345678')

    def test_login_required(self):
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 302)

    def test_permissions(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('clientes_lista')).status_code, 403)
        self.user.user_permissions.add(Permission.objects.get(codename='view_cliente'))
        self.assertEqual(self.client.get(reverse('clientes_lista')).status_code, 200)

    def test_consentimiento_y_baja(self):
        self.client.force_login(self.user)
        self.user.user_permissions.add(Permission.objects.get(codename='change_cliente'))
        self.assertFalse(self.cliente.permite_whatsapp)
        response = self.client.post(reverse('clientes_consentimiento', args=[self.cliente.pk]), {'evidencia':'Consentimiento escrito de prueba', 'confirmacion':'on'})
        self.assertEqual(response.status_code, 302)
        self.cliente.refresh_from_db()
        self.assertTrue(self.cliente.permite_whatsapp)
        self.assertEqual(self.client.get(reverse('clientes_baja', args=[self.cliente.pk])).status_code, 405)
        self.client.post(reverse('clientes_baja', args=[self.cliente.pk]))
        self.cliente.refresh_from_db()
        self.assertFalse(self.cliente.permite_whatsapp)

    def test_cambio_numero_revoca_consentimiento(self):
        self.cliente.consentimiento_whatsapp = timezone.now()
        self.cliente.evidencia_consentimiento = 'Autorización de prueba'
        self.cliente.save()
        self.client.force_login(self.user)
        self.user.user_permissions.add(Permission.objects.get(codename='change_cliente'))
        self.client.post(reverse('clientes_editar', args=[self.cliente.pk]), {'nombre':'Ejemplo','telefono':'+50287654321','correo':''})
        self.cliente.refresh_from_db()
        self.assertFalse(self.cliente.permite_whatsapp)
