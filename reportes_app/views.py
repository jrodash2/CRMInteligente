from datetime import timedelta
from django.contrib.auth.decorators import login_required,permission_required
from django.http import HttpResponse,HttpResponseBadRequest
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from .forms import FiltroForm
from .services import resumen,PERMISOS
from .exports import excel,pdf

@login_required
@permission_required(PERMISOS,raise_exception=True)
@never_cache
def panel(request):
    hoy=timezone.localdate()
    form=FiltroForm(request.GET if request.GET else {'inicio':hoy-timedelta(days=29),'fin':hoy})
    datos=None
    if form.is_valid():
        a,b=form.cleaned_data['inicio'],form.cleaned_data['fin']
        datos=resumen(a,b)
        formato=request.GET.get('formato')
        if formato in ('xlsx','pdf'):
            contenido=excel(datos,a,b) if formato=='xlsx' else pdf(datos,a,b)
            mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' if formato=='xlsx' else 'application/pdf'
            response=HttpResponse(contenido,content_type=mime)
            response['Content-Disposition']=f'attachment; filename="reporte_{a}_{b}.{formato}"'
            return response
    elif request.GET.get('formato'):
        return HttpResponseBadRequest('Período inválido.')
    return render(request,'reportes/panel.html',{'form':form,'datos':datos})
