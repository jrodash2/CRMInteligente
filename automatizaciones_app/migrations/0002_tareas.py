from django.db import migrations

def crear(apps,schema_editor):
    Tarea=apps.get_model('automatizaciones_app','Tarea')
    for codigo,intervalo in [('whatsapp',15),('correo',60),('informe',1440)]:
        Tarea.objects.get_or_create(codigo=codigo,defaults={'intervalo_minutos':intervalo,'activa':False})

class Migration(migrations.Migration):
    dependencies=[('automatizaciones_app','0001_initial')]
    operations=[migrations.RunPython(crear,migrations.RunPython.noop)]
