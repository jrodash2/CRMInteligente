from datetime import timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from prospectos_app.models import Prospecto
from .services import resumen
from .exports import excel,pdf
from openpyxl import load_workbook
from io import BytesIO

class ReporteTests(TestCase):
    def test_permisos(self):
        u=get_user_model().objects.create_user('operador')
        self.client.force_login(u)
        self.assertEqual(self.client.get(reverse('reportes_panel')).status_code,403)
    def test_reporte(self):
        Prospecto.objects.create(nombre='Ejemplo',departamento='=1+1')
        hoy=timezone.localdate()
        datos=resumen(hoy,hoy)
        self.assertEqual(dict(datos['indicadores'])['Prospectos registrados'],1)
        wb=load_workbook(BytesIO(excel(datos,hoy,hoy)))
        self.assertEqual(wb['Detalle 3']['A3'].value,'=1+1')
        self.assertEqual(wb['Detalle 3']['A3'].data_type,'s')
        self.assertTrue(pdf(datos,hoy,hoy).startswith(b'%PDF'))
    def test_periodo_invalido(self):
        u=get_user_model().objects.create_superuser('admin','admin@example.com','test-password-123')
        self.client.force_login(u)
        self.assertEqual(self.client.get(reverse('reportes_panel'),{'inicio':'2026-12-02','fin':'2026-01-01','formato':'pdf'}).status_code,400)
