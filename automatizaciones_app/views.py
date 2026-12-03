from django.conf import settings
from django.contrib.auth.decorators import login_required,permission_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import render,redirect,get_object_or_404
from django.utils import timezone
from .models import Tarea,Ejecucion,InformeDiario
from .forms import TareaForm

@login_required
@permission_required('automatizaciones_app.view_tarea',raise_exception=True)
def panel(request):
    tareas=Tarea.objects.order_by('codigo')
    historial=Ejecucion.objects.select_related('tarea').order_by('-inicio') if request.user.has_perm('automatizaciones_app.view_ejecucion') else Ejecucion.objects.none()
    return render(request,'automatizaciones/panel.html',{'tareas':tareas,'page':Paginator(historial,20).get_page(request.GET.get('page')),'enabled':settings.AUTOMATIZACIONES_ENABLED})

@login_required
@permission_required(('automatizaciones_app.view_tarea','automatizaciones_app.change_tarea'),raise_exception=True)
def editar(request,pk):
    with transaction.atomic():
        t=get_object_or_404(Tarea.objects.select_for_update(),pk=pk)
        form=TareaForm(request.POST if request.method=='POST' else None,instance=t)
        if request.method=='POST' and form.is_valid():
            t=form.save(commit=False)
            if 'activa' in form.changed_data and t.activa:
                t.proxima=timezone.now()
            t.save()
            messages.success(request,'Configuración guardada. El cron ejecutará las tareas habilitadas.')
            return redirect('automatizaciones_panel')
    return render(request,'automatizaciones/form.html',{'form':form,'t':t})

@login_required
@permission_required('automatizaciones_app.view_informediario',raise_exception=True)
def informes(request):
    return render(request,'automatizaciones/informes.html',{'page':Paginator(InformeDiario.objects.order_by('-fecha'),15).get_page(request.GET.get('page'))})
