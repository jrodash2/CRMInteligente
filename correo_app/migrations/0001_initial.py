from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [('prospectos_app','0001_initial')]
    operations = [migrations.CreateModel(name='Correo',fields=[
        ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
        ('graph_id',models.CharField(max_length=255,unique=True)),
        ('conversacion',models.CharField(max_length=255,blank=True,db_index=True)),
        ('carpeta',models.CharField(max_length=20,choices=[('inbox','Recibidos'),('sentitems','Enviados'),('junkemail','No deseados')])),
        ('asunto',models.CharField(max_length=500,blank=True)),
        ('remitente',models.EmailField(blank=True,max_length=254)),
        ('destinatarios',models.JSONField(default=list)),
        ('extracto',models.TextField(blank=True)),
        ('fecha',models.DateTimeField(db_index=True)),
        ('prospecto',models.ForeignKey('prospectos_app.Prospecto',null=True,blank=True,on_delete=django.db.models.deletion.SET_NULL,related_name='correos')),
        ('actualizado',models.DateTimeField(auto_now=True)),
    ])]
