import re
from zipfile import ZipFile, BadZipFile
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from clientes_app.models import Cliente
from .models import Prospecto

@transaction.atomic
def convertir(pk):
    p = Prospecto.objects.select_for_update().get(pk=pk)
    if p.cliente_id:
        return p.cliente
    if p.estado == 'baja':
        raise ValidationError('No se puede convertir un prospecto dado de baja.')
    filtros = Q(pk__in=[])
    if p.correo:
        filtros |= Q(correo__iexact=p.correo)
    if p.telefono:
        filtros |= Q(telefono=p.telefono)
    if Cliente.objects.filter(filtros).exists():
        raise ValidationError('Ya existe un cliente con este contacto. Revise los registros antes de convertir.')
    c = Cliente(nombre=p.nombre,correo=p.correo,telefono=p.telefono)
    c.full_clean()
    c.save()
    p.cliente = c
    p.estado = 'ganado'
    p.save(update_fields=['cliente','estado','actualizado'])
    return c

COLUMNAS = ('nombre','tipo','departamento','municipio','contacto','correo','telefono','fuente','necesidad')

def importar_excel(archivo):
    from openpyxl import load_workbook
    try:
        with ZipFile(archivo) as z:
            if len(z.infolist()) > 200 or sum(i.file_size for i in z.infolist()) > 16*1024*1024:
                raise ValidationError('Archivo expandido demasiado grande.')
        archivo.seek(0)
        libro = load_workbook(archivo,read_only=True,data_only=False,keep_links=False)
    except ValidationError:
        raise
    except Exception as exc:
        raise ValidationError('No se pudo leer el archivo Excel.') from exc
    nuevos, omitidos, errores = 0, 0, []
    try:
        ws = libro.active
        filas = ws.iter_rows(max_col=len(COLUMNAS),values_only=True)
        encabezado = tuple(str(x or '').strip().lower() for x in next(filas,()))
        if encabezado != COLUMNAS:
            raise ValidationError('Encabezados requeridos: '+', '.join(COLUMNAS))
        with transaction.atomic():
            for i, fila in enumerate(filas,2):
                if i > 501:
                    raise ValidationError('Máximo 500 filas por archivo. No se guardaron cambios.')
                if not any(v is not None for v in fila):
                    continue
                datos = {k:str(v if v is not None else '').strip() for k,v in zip(COLUMNAS,fila)}
                if any(v.startswith('=') for v in datos.values()):
                    errores.append(f'Fila {i}: no se admiten fórmulas.')
                    continue
                datos['tipo'] = datos['tipo'] or 'privado'
                datos['correo'] = datos['correo'].lower()
                if re.fullmatch(r'[0-9]{8}',datos['telefono']):
                    datos['telefono'] = '+502'+datos['telefono']
                p = Prospecto(**datos)
                try:
                    p.full_clean()
                except ValidationError as exc:
                    errores.append(f'Fila {i}: '+', '.join(exc.messages))
                    continue
                duplicado = Q(nombre__iexact=p.nombre,municipio__iexact=p.municipio)
                if p.correo:
                    duplicado |= Q(correo__iexact=p.correo)
                if p.telefono:
                    duplicado |= Q(telefono=p.telefono)
                if Prospecto.objects.filter(duplicado).exists():
                    omitidos += 1
                    continue
                p.save()
                nuevos += 1
    finally:
        libro.close()
    return {'nuevos':nuevos,'omitidos':omitidos,'errores':errores}
