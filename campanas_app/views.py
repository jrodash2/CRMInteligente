from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Campana
from .forms import CampanaForm
from .services import aprobar, cancelar

@login_required
@permission_required('campanas_app.view_campana',raise_exception=True)
def lista(request):
    qs = Campana.objects.select_related('plantilla').annotate(total=Count('mensajes')).order_by('-creado')
    return render(request,'campanas/lista.html',{'page':Paginator(qs,20).get_page(request.GET.get('page'))})

@login_required
@permission_required(('campanas_app.add_campana','clientes_app.view_cliente'),raise_exception=True)
def crear(request):
    form = CampanaForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            c = form.save(commit=False)
            c.creado_por = request.user
            c.save()
            form.save_m2m()
        messages.success(request,'Borrador creado. No se ha enviado ningún mensaje.')
        return redirect('campanas_detalle',pk=c.pk)
    return render(request,'campanas/form.html',{'form':form})

@login_required
@permission_required('campanas_app.view_campana',raise_exception=True)
def detalle(request,pk):
    c = get_object_or_404(Campana,pk=pk)
    estados = dict(c.mensajes.values_list('estado').annotate(total=Count('pk')))
    return render(request,'campanas/detalle.html',{'c':c,'estados':estados,'total':sum(estados.values()),'seleccionados':c.destinatarios.count()})

@login_required
@permission_required(('campanas_app.view_campana','campanas_app.aprobar_campana'),raise_exception=True)
@require_POST
def aprobar_view(request,pk):
    get_object_or_404(Campana,pk=pk)
    try:
        n = aprobar(pk,request.user)
        messages.success(request,f'Campaña aprobada. {n} mensajes en cola.')
    except ValidationError as exc:
        messages.error(request,' '.join(exc.messages))
    return redirect('campanas_detalle',pk=pk)

@login_required
@permission_required(('campanas_app.view_campana','campanas_app.cancelar_campana'),raise_exception=True)
@require_POST
def cancelar_view(request,pk):
    get_object_or_404(Campana,pk=pk)
    n = cancelar(pk,request.user)
    messages.success(request,f'Campaña cancelada: {n} mensajes pendientes anulados. Los envíos en curso no se pueden retirar.')
    return redirect('campanas_detalle',pk=pk)
