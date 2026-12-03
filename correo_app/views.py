from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required,permission_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render,redirect,get_object_or_404
from django.views.decorators.http import require_POST
from .models import Correo
from .forms import VincularForm

@login_required
@permission_required('correo_app.view_correo',raise_exception=True)
def lista(request):
    qs=Correo.objects.select_related('prospecto').order_by('-fecha','-pk')
    carpeta=request.GET.get('carpeta','')
    q=request.GET.get('q','').strip()[:200]
    if carpeta in ('inbox','sentitems','junkemail'):
        qs=qs.filter(carpeta=carpeta)
    if q: qs=qs.filter(Q(asunto__icontains=q)|Q(remitente__icontains=q))
    return render(request,'correo/lista.html',{'page':Paginator(qs,25).get_page(request.GET.get('page')),'carpeta':carpeta,'q':q,'enabled':settings.CORREO_ENABLED})

@login_required
@permission_required('correo_app.view_correo',raise_exception=True)
def detalle(request,pk):
    c=get_object_or_404(Correo,pk=pk)
    vincular=request.user.has_perms(('correo_app.change_correo','prospectos_app.view_prospecto'))
    return render(request,'correo/detalle.html',{'c':c,'form':VincularForm(initial={'prospecto':c.prospecto_id}) if vincular else None})

@login_required
@permission_required(('correo_app.view_correo','correo_app.change_correo','prospectos_app.view_prospecto'),raise_exception=True)
@require_POST
def vincular(request,pk):
    c=get_object_or_404(Correo,pk=pk)
    form=VincularForm(request.POST)
    if form.is_valid():
        c.prospecto=form.cleaned_data['prospecto']
        c.save(update_fields=['prospecto','actualizado'])
        messages.success(request,'Vínculo actualizado.')
    else:
        messages.error(request,'Prospecto inválido.')
    return redirect('correo_detalle',pk=pk)
