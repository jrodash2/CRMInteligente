from django.conf import settings
from django.db import models

class Borrador(models.Model):
    prospecto = models.ForeignKey('prospectos_app.Prospecto',on_delete=models.PROTECT,related_name='borradores_ia')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='borradores_ia')
    tipo = models.CharField(max_length=20,choices=[('propuesta','Propuesta comercial'),('correo','Correo electrónico'),('whatsapp','Borrador WhatsApp'),('analisis','Análisis de respuesta'),('seguimiento','Seguimiento comercial')])
    resultado = models.TextField(blank=True)
    estado = models.CharField(max_length=15,choices=[('procesando','Procesando'),('borrador','Borrador'),('revisado','Revisado'),('error','Error')],default='procesando',db_index=True)
    modelo = models.CharField(max_length=100,blank=True)
    tokens_entrada = models.PositiveIntegerField(default=0)
    tokens_salida = models.PositiveIntegerField(default=0)
    creado = models.DateTimeField(auto_now_add=True)
    revisado_por = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,null=True,blank=True,related_name='revisiones_ia')
    revisado_en = models.DateTimeField(null=True,blank=True)
    class Meta:
        permissions = [('revisar_borrador','Puede revisar borradores IA')]
    def __str__(self):
        return f'{self.prospecto} - {self.get_tipo_display()}'
