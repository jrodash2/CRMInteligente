from io import BytesIO
from django.test import TestCase
from django.core.exceptions import ValidationError
from openpyxl import Workbook
from .models import Prospecto
from .services import convertir,importar_excel,COLUMNAS

class ProspectoTests(TestCase):
    def test_conversion_no_consentimiento(self):
        p=Prospecto.objects.create(nombre='Empresa',telefono='+50212345678')
        c=convertir(p.pk)
        self.assertFalse(c.permite_whatsapp)
        self.assertEqual(convertir(p.pk).pk,c.pk)
    def test_baja(self):
        p=Prospecto.objects.create(nombre='Empresa',estado='baja')
        with self.assertRaises(ValidationError):
            convertir(p.pk)
    def test_importacion(self):
        wb=Workbook()
        wb.active.append(COLUMNAS)
        row=['Empresa','privado','Guatemala','Guatemala','','','12345678','','']
        wb.active.append(row)
        wb.active.append(row)
        b=BytesIO()
        wb.save(b)
        b.seek(0)
        resultado=importar_excel(b)
        self.assertEqual(resultado['nuevos'],1)
        self.assertEqual(resultado['omitidos'],1)
        self.assertEqual(Prospecto.objects.get().telefono,'+50212345678')
