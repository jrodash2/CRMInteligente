from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL),('clientes_app','0001_initial'),('whatsapp_app','0001_initial')]
    operations = [migrations.CreateModel(name='Campana', fields=[
        ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
        ('nombre',models.CharField(max_length=150)),
        ('programado',models.DateTimeField(default=django.utils.timezone.now)),
        ('estado',models.CharField(choices=[('borrador','Borrador'),('aprobada','Aprobada'),('cancelada','Cancelada')],default='borrador',max_length=12)),
        ('aprobado_en',models.DateTimeField(blank=True,null=True)),
        ('creado',models.DateTimeField(auto_now_add=True)),
        ('plantilla',models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,to='whatsapp_app.plantilla')),
        ('destinatarios',models.ManyToManyField(blank=True,to='clientes_app.cliente')),
        ('creado_por',models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name='campanas_creadas',to=settings.AUTH_USER_MODEL)),
        ('aprobado_por',models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,related_name='campanas_aprobadas',to=settings.AUTH_USER_MODEL))
    ],options={'permissions':[('aprobar_campana','Puede aprobar campañas'),('cancelar_campana','Puede cancelar campañas')]})]
