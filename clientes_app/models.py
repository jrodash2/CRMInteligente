from django.db import models
from django.core.validators import RegexValidator

class Cliente(models.Model):
    nombre = models.CharField(max_length=200)
    correo = models.EmailField(blank=True)
    telefono = models.CharField(max_length=16, blank=True, validators=[RegexValidator(r'^\+[1-9]\d{7,14}$', 'Utilice formato internacional E.164')])
    consentimiento_whatsapp = models.DateTimeField(null=True, blank=True)
    evidencia_consentimiento = models.TextField(blank=True)
    baja_whatsapp = models.DateTimeField(null=True, blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    @property
    def permite_whatsapp(self):
        return bool(self.telefono and self.consentimiento_whatsapp and self.evidencia_consentimiento.strip() and not self.baja_whatsapp)

    def __str__(self):
        return self.nombre
