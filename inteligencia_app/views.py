from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required,permission_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404,render,redirect
from django.utils import timezone
from prospectos_app.models import Prospecto
from .models import Borrador
from .forms import GenerarForm, RevisarForm
from .services import solicitar

@login_required
@permission_required(('inteligencia_app.view_borrador','prospectos_app.view_prospecto'),raise_exception=True)
def lista(request):
    qs=Borrador.objects.select_related('prospecto','usuario').order_by('-creado')
    return render(request,'inteligencia/lista.html',{'page':Paginator(qs,20).get_page(request.GET.get('page')),'enabled':settings.IA_ENABLED})

@login_required
@permission_required(('inteligencia_app.add_borrador','inteligencia_app.view_borrador','prospectos_app.view_prospecto'),raise_exception=True)
def generar(request,pk):
    p=get_object_or_404(Prospecto,pk=pk)
    form=GenerarForm(request.POST if request.method=='POST' else None)
    if request.method=='POST' and form.is_valid():
        try:
            b=solicitar(p,request.user,form.cleaned_data['tipo'],form.cleaned_data['contexto'])
            return redirect('ia_detalle',pk=b.pk)
        except ValidationError as exc:
            form.add_error(None,exc)
    return render(request,'inteligencia/generar.html',{'p':p,'form':form,'enabled':settings.IA_ENABLED})

@login_required
@permission_required(('inteligencia_app.view_borrador','prospectos_app.view_prospecto'),raise_exception=True)
def detalle(request,pk):
    b=get_object_or_404(Borrador.objects.select_related('prospecto'),pk=pk)
    return render(request,'inteligencia/detalle.html',{'b':b,'form':RevisarForm(initial={'resultado':b.resultado})})

@login_required
@permission_required(('inteligencia_app.revisar_borrador','inteligencia_app.view_borrador','prospectos_app.view_prospecto'),raise_exception=True)
def revisar(request,pk):
    if request.method!='POST':
        from django.http import HttpResponseNotAllowed
        return HttpResponseNotAllowed(['POST'])
    form=RevisarForm(request.POST)
    if form.is_valid():
        with transaction.atomic():
            b=get_object_or_404(Borrador.objects.select_for_update(),pk=pk)
            if b.estado!='borrador':
                messages.error(request,'El borrador no está pendiente de revisión.')
            elif b.prospecto.estado=='baja' and b.tipo!='analisis':
                messages.error(request,'Prospecto dado de baja.')
            else:
                b.resultado=form.cleaned_data['resultado']
                b.estado='revisado'
                b.revisado_por=request.user
                b.revisado_en=timezone.now()
                b.save(update_fields=['resultado','estado','revisado_por','revisado_en'])
                messages.success(request,'Borrador revisado. No se ha enviado ningún mensaje.')
    else:
        messages.error(request,'Revise el contenido.')
    return redirect('ia_detalle',pk=pk)
