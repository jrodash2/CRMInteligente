from django.db import models
from django.utils import timezone
from clientes_app.models import Cliente

class Plantilla(models.Model):
    nombre = models.SlugField(max_length=150)
    idioma = models.CharField(max_length=20, default='es')
    activa = models.BooleanField(default=False, help_text='Activar solo tras verificar aprobación en Meta. Esta fase admite plantillas sin variables.')
    class Meta:
        unique_together = ('nombre', 'idioma')
    def __str__(self):
        return f'{self.nombre} ({self.idioma})'

class Mensaje(models.Model):
    ESTADOS = [(s,s) for s in ('pendiente','procesando','aceptado','sent','delivered','read','failed','incierto','cancelado','recibido')]
    campana = models.ForeignKey('campanas_app.Campana', null=True, blank=True, on_delete=models.PROTECT, related_name='mensajes')
    cliente = models.ForeignKey(Cliente, null=True, blank=True, on_delete=models.SET_NULL)
    plantilla = models.ForeignKey(Plantilla, null=True, blank=True, on_delete=models.PROTECT)
    numero = models.CharField(max_length=20)
    direccion = models.CharField(max_length=10, choices=[('saliente','Saliente'),('entrante','Entrante')], default='saliente')
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente', db_index=True)
    meta_id = models.CharField(max_length=255, unique=True, null=True, blank=True)
    texto = models.TextField(blank=True)
    error = models.CharField(max_length=250, blank=True)
    programado = models.DateTimeField(default=timezone.now, db_index=True)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=('campana','numero'),name='wa_campana_numero_unico')]
    def __str__(self):
        return f'{self.numero} - {self.estado}'
