from django.contrib import messages
from django.contrib.auth.decorators import login_required,permission_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q,Count
from django.shortcuts import render,redirect,get_object_or_404
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.http import HttpResponse
from .models import Prospecto
from .forms import ProspectoForm,ActividadForm,ImportarForm
from .services import convertir,importar_excel,COLUMNAS

@login_required
@permission_required('prospectos_app.view_prospecto',raise_exception=True)
def lista(request):
    q=request.GET.get('q','').strip()[:200]
    estado=request.GET.get('estado','')
    tipo=request.GET.get('tipo','')
    departamento=request.GET.get('departamento','').strip()[:80]
    qs=Prospecto.objects.all()
    if q:
        qs=qs.filter(Q(nombre__icontains=q)|Q(municipio__icontains=q)|Q(correo__icontains=q))
    if estado: qs=qs.filter(estado=estado)
    if tipo: qs=qs.filter(tipo=tipo)
    if departamento: qs=qs.filter(departamento__icontains=departamento)
    query=request.GET.copy()
    query.pop('page',None)
    return render(request,'prospectos/lista.html',{'page':Paginator(qs.order_by('-prioridad','-creado'),20).get_page(request.GET.get('page')),'q':q,'estado':estado,'tipo':tipo,'departamento':departamento,'estados':Prospecto._meta.get_field('estado').choices,'tipos':Prospecto._meta.get_field('tipo').choices,'query':query.urlencode(),'resumen':qs.values('estado').annotate(total=Count('pk'))})

@login_required
@permission_required('prospectos_app.add_prospecto',raise_exception=True)
def crear(request):
    form=ProspectoForm(request.POST if request.method=='POST' else None)
    if request.method=='POST' and form.is_valid():
        p=form.save()
        return redirect('prospectos_detalle',pk=p.pk)
    return render(request,'prospectos/form.html',{'form':form,'titulo':'Nuevo prospecto'})

@login_required
@permission_required('prospectos_app.change_prospecto',raise_exception=True)
def editar(request,pk):
    p=get_object_or_404(Prospecto,pk=pk)
    form=ProspectoForm(request.POST if request.method=='POST' else None,instance=p)
    if request.method=='POST' and form.is_valid():
        form.save()
        return redirect('prospectos_detalle',pk=pk)
    return render(request,'prospectos/form.html',{'form':form,'titulo':'Editar prospecto'})

@login_required
@permission_required('prospectos_app.view_prospecto',raise_exception=True)
def detalle(request,pk):
    p=get_object_or_404(Prospecto,pk=pk)
    return render(request,'prospectos/detalle.html',{'p':p,'actividades':p.actividades.select_related('usuario').order_by('-fecha')[:100] if request.user.has_perm('prospectos_app.view_actividad') else [],'form':ActividadForm()})

@login_required
@permission_required(('prospectos_app.view_prospecto','prospectos_app.add_actividad'),raise_exception=True)
@require_POST
def actividad(request,pk):
    p=get_object_or_404(Prospecto,pk=pk)
    form=ActividadForm(request.POST)
    if form.is_valid():
        a=form.save(commit=False)
        a.prospecto=p
        a.usuario=request.user
        a.save()
        messages.success(request,'Actividad registrada.')
    else:
        messages.error(request,'Complete el canal y el detalle.')
    return redirect('prospectos_detalle',pk=pk)

@login_required
@permission_required(('prospectos_app.change_prospecto','clientes_app.add_cliente'),raise_exception=True)
@require_POST
def convertir_view(request,pk):
    get_object_or_404(Prospecto,pk=pk)
    try:
        convertir(pk)
        messages.success(request,'Cliente vinculado. WhatsApp sigue sin autorización.')
    except ValidationError as exc:
        messages.error(request,' '.join(exc.messages))
    return redirect('prospectos_detalle',pk=pk)

@login_required
@permission_required('prospectos_app.add_prospecto',raise_exception=True)
def importar(request):
    form=ImportarForm(request.POST if request.method=='POST' else None,request.FILES if request.method=='POST' else None)
    resultado=None
    if request.method=='POST' and form.is_valid():
        try:
            resultado=importar_excel(form.cleaned_data['archivo'])
        except ValidationError as exc:
            form.add_error('archivo',exc)
    return render(request,'prospectos/importar.html',{'form':form,'resultado':resultado})

@login_required
@permission_required('prospectos_app.add_prospecto',raise_exception=True)
def plantilla(request):
    from openpyxl import Workbook
    from io import BytesIO
    wb=Workbook()
    wb.active.append(COLUMNAS)
    buffer=BytesIO()
    wb.save(buffer)
    response=HttpResponse(buffer.getvalue(),content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition']='attachment; filename="prospectos.xlsx"'
    return response
