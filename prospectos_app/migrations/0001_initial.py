from django.db import migrations, models
from django.conf import settings
from django.core.validators import RegexValidator, MaxValueValidator
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [('clientes_app','0001_initial'),migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name='Prospecto',fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('nombre',models.CharField(max_length=200) ),
            ('tipo',models.CharField(max_length=20, choices=[('privado','Empresa privada'),('municipalidad','Municipalidad'),('otro','Otro')], default='privado') ),
            ('departamento',models.CharField(max_length=80, blank=True) ),
            ('municipio',models.CharField(max_length=100, blank=True) ),
            ('contacto',models.CharField(max_length=150, blank=True) ),
            ('correo',models.EmailField(blank=True,max_length=254) ),
            ('telefono',models.CharField(max_length=16, blank=True, validators=[RegexValidator(r'^\+[1-9]\d{7,14}$','Use formato E.164')]) ),
            ('fuente',models.URLField(blank=True,max_length=500) ),
            ('necesidad',models.TextField(blank=True) ),
            ('estado',models.CharField(max_length=20,choices=[('nuevo','Nuevo'),('contactado','Contactado'),('interesado','Interesado'),('cotizado','Cotizado'),('ganado','Ganado'),('perdido','Perdido'),('baja','No contactar')],default='nuevo',db_index=True) ),
            ('prioridad',models.PositiveSmallIntegerField(default=0,validators=[MaxValueValidator(100)]) ),
            ('proximo_contacto',models.DateField(null=True,blank=True) ),
            ('cliente',models.OneToOneField('clientes_app.Cliente',null=True,blank=True,on_delete=django.db.models.deletion.PROTECT) ),
            ('creado',models.DateTimeField(auto_now_add=True) ),
            ('actualizado',models.DateTimeField(auto_now=True) ),
        ]),
        migrations.CreateModel(name='Actividad',fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('prospecto',models.ForeignKey('prospectos_app.Prospecto',on_delete=django.db.models.deletion.PROTECT,related_name='actividades') ),
            ('usuario',models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=django.db.models.deletion.PROTECT) ),
            ('canal',models.CharField(max_length=20,choices=[('correo','Correo'),('telefono','Teléfono'),('whatsapp','WhatsApp'),('reunion','Reunión'),('nota','Nota')]) ),
            ('detalle',models.TextField() ),
            ('fecha',models.DateTimeField(auto_now_add=True) ),
        ])
    ]
