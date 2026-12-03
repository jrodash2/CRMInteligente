from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [('whatsapp_app','0001_initial'),('campanas_app','0001_initial')]
    operations = [
        migrations.AddField(model_name='mensaje',name='campana',field=models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,related_name='mensajes',to='campanas_app.campana')),
        migrations.AddConstraint(model_name='mensaje',constraint=models.UniqueConstraint(fields=('campana','numero'),name='wa_campana_numero_unico'))
    ]
