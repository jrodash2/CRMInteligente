from django.conf import settings
from django.db import models
from django.utils import timezone

class Campana(models.Model):
    ESTADOS = [('borrador','Borrador'),('aprobada','Aprobada'),('cancelada','Cancelada')]
    nombre = models.CharField(max_length=150)
    plantilla = models.ForeignKey('whatsapp_app.Plantilla', on_delete=models.PROTECT)
    destinatarios = models.ManyToManyField('clientes_app.Cliente', blank=True)
    programado = models.DateTimeField(default=timezone.now)
    estado = models.CharField(max_length=12, choices=ESTADOS, default='borrador')
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='campanas_creadas')
    aprobado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name='campanas_aprobadas')
    aprobado_en = models.DateTimeField(null=True, blank=True)
    creado = models.DateTimeField(auto_now_add=True)
    class Meta:
        permissions = [('aprobar_campana','Puede aprobar campañas'),('cancelar_campana','Puede cancelar campañas')]
    def __str__(self):
        return self.nombre
