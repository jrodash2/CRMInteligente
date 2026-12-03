from django.db import models

class Correo(models.Model):
    graph_id = models.CharField(max_length=255,unique=True)
    conversacion = models.CharField(max_length=255,blank=True,db_index=True)
    carpeta = models.CharField(max_length=20,choices=[('inbox','Recibidos'),('sentitems','Enviados'),('junkemail','No deseados')])
    asunto = models.CharField(max_length=500,blank=True)
    remitente = models.EmailField(blank=True)
    destinatarios = models.JSONField(default=list)
    extracto = models.TextField(blank=True)
    fecha = models.DateTimeField(db_index=True)
    prospecto = models.ForeignKey('prospectos_app.Prospecto',null=True,blank=True,on_delete=models.SET_NULL,related_name='correos')
    actualizado = models.DateTimeField(auto_now=True)
    def __str__(self):
        return self.asunto or '(Sin asunto)'
