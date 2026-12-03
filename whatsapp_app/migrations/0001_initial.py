from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone

class Migration(migrations.Migration):
    initial = True
    dependencies = [('clientes_app','0001_initial')]
    operations = [
        migrations.CreateModel(name='Plantilla',fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('nombre',models.SlugField(max_length=150)),('idioma',models.CharField(default='es',max_length=20)),
            ('activa',models.BooleanField(default=False,help_text='Activar solo tras verificar aprobación en Meta. Esta fase admite plantillas sin variables.'))
        ],options={'unique_together':{('nombre','idioma')}}),
        migrations.CreateModel(name='Mensaje',fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('numero',models.CharField(max_length=20)),
            ('direccion',models.CharField(choices=[('saliente','Saliente'),('entrante','Entrante')],default='saliente',max_length=10)),
            ('estado',models.CharField(choices=[(s,s) for s in ('pendiente','procesando','aceptado','sent','delivered','read','failed','incierto','cancelado','recibido')],db_index=True,default='pendiente',max_length=20)),
            ('meta_id',models.CharField(blank=True,max_length=255,null=True,unique=True)),
            ('texto',models.TextField(blank=True)),('error',models.CharField(blank=True,max_length=250)),
            ('programado',models.DateTimeField(db_index=True,default=django.utils.timezone.now)),
            ('creado',models.DateTimeField(auto_now_add=True)),('actualizado',models.DateTimeField(auto_now=True)),
            ('cliente',models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,to='clientes_app.cliente')),
            ('plantilla',models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,to='whatsapp_app.plantilla'))
        ])
    ]
