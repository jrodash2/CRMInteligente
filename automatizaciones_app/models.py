from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

class Tarea(models.Model):
    codigo = models.CharField(max_length=30,unique=True,choices=[('whatsapp','Cola WhatsApp'),('correo','Sincronizar correo'),('informe','Informe comercial')])
    activa = models.BooleanField(default=False)
    intervalo_minutos = models.PositiveIntegerField(default=60,validators=[MinValueValidator(15),MaxValueValidator(10080)])
    proxima = models.DateTimeField(default=timezone.now,db_index=True)
    ultima = models.DateTimeField(null=True,blank=True)
    def __str__(self):
        return self.get_codigo_display()

class Ejecucion(models.Model):
    tarea = models.ForeignKey('automatizaciones_app.Tarea',on_delete=models.PROTECT,related_name='ejecuciones')
    inicio = models.DateTimeField(auto_now_add=True)
    fin = models.DateTimeField(null=True,blank=True)
    estado = models.CharField(max_length=15,choices=[('ejecutando','Ejecutando'),('correcta','Correcta'),('error','Error'),('omitida','Omitida'),('interrumpida','Interrumpida')],default='ejecutando',db_index=True)
    resumen = models.TextField(blank=True)

class InformeDiario(models.Model):
    fecha = models.DateField(unique=True)
    datos = models.JSONField(default=dict)
    actualizado = models.DateTimeField(auto_now=True)
