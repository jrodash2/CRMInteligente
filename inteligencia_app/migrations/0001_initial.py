from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [('prospectos_app','0001_initial'),migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(name='Borrador',fields=[
        ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
        ('prospecto',models.ForeignKey('prospectos_app.Prospecto',on_delete=django.db.models.deletion.PROTECT,related_name='borradores_ia')),
        ('usuario',models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=django.db.models.deletion.PROTECT,related_name='borradores_ia')),
        ('tipo',models.CharField(max_length=20,choices=[('propuesta','Propuesta comercial'),('correo','Correo electrónico'),('whatsapp','Borrador WhatsApp'),('analisis','Análisis de respuesta'),('seguimiento','Seguimiento comercial')])),
        ('resultado',models.TextField(blank=True)),
        ('estado',models.CharField(max_length=15,choices=[('procesando','Procesando'),('borrador','Borrador'),('revisado','Revisado'),('error','Error')],default='procesando',db_index=True)),
        ('modelo',models.CharField(max_length=100,blank=True)),
        ('tokens_entrada',models.PositiveIntegerField(default=0)),
        ('tokens_salida',models.PositiveIntegerField(default=0)),
        ('creado',models.DateTimeField(auto_now_add=True)),
        ('revisado_por',models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=django.db.models.deletion.PROTECT,null=True,blank=True,related_name='revisiones_ia')),
        ('revisado_en',models.DateTimeField(null=True,blank=True)),
    ],options={'permissions':[('revisar_borrador','Puede revisar borradores IA')]})]
