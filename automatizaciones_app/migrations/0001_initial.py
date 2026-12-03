from django.db import migrations, models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
migrations.CreateModel(name='Tarea',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
('codigo',models.CharField(max_length=30,unique=True,choices=[('whatsapp','Cola WhatsApp'),('correo','Sincronizar correo'),('informe','Informe comercial')])),
('activa',models.BooleanField(default=False)),
('intervalo_minutos',models.PositiveIntegerField(default=60,validators=[MinValueValidator(15),MaxValueValidator(10080)])),
('proxima',models.DateTimeField(default=timezone.now,db_index=True)),
('ultima',models.DateTimeField(null=True,blank=True)),]),
migrations.CreateModel(name='Ejecucion',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
('tarea',models.ForeignKey('automatizaciones_app.Tarea',on_delete=django.db.models.deletion.PROTECT,related_name='ejecuciones')),
('inicio',models.DateTimeField(auto_now_add=True)),
('fin',models.DateTimeField(null=True,blank=True)),
('estado',models.CharField(max_length=15,choices=[('ejecutando','Ejecutando'),('correcta','Correcta'),('error','Error'),('omitida','Omitida'),('interrumpida','Interrumpida')],default='ejecutando',db_index=True)),
('resumen',models.TextField(blank=True)),]),
migrations.CreateModel(name='InformeDiario',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
('fecha',models.DateField(unique=True)),
('datos',models.JSONField(default=dict)),
('actualizado',models.DateTimeField(auto_now=True)),]),
    ]
