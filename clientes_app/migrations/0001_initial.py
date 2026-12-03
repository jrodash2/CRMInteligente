from django.db import migrations, models
import django.core.validators

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Cliente',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=200)),
                ('correo', models.EmailField(blank=True, max_length=254)),
                ('telefono', models.CharField(blank=True, max_length=16, validators=[django.core.validators.RegexValidator(r'^\+[1-9]\d{7,14}$', 'Utilice formato internacional E.164')])),
                ('consentimiento_whatsapp', models.DateTimeField(blank=True, null=True)),
                ('evidencia_consentimiento', models.TextField(blank=True)),
                ('baja_whatsapp', models.DateTimeField(blank=True, null=True)),
                ('creado', models.DateTimeField(auto_now_add=True)),
            ],
        ),
    ]
