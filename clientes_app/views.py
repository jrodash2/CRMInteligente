from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Cliente
from .forms import ClienteForm, ConsentimientoForm

@login_required
@permission_required('clientes_app.view_cliente', raise_exception=True)
def dashboard(request):
    clientes = Cliente.objects.all()
    autorizados = sum(c.permite_whatsapp for c in clientes.only('telefono','consentimiento_whatsapp','evidencia_consentimiento','baja_whatsapp').iterator())
    return render(request, 'clientes/dashboard.html', {'total': clientes.count(), 'autorizados': autorizados, 'bajas': clientes.filter(baja_whatsapp__isnull=False).count(), 'recientes': clientes.order_by('-creado')[:5]})

@login_required
@permission_required('clientes_app.view_cliente', raise_exception=True)
def lista(request):
    q = request.GET.get('q', '').strip()[:200]
    clientes = Cliente.objects.order_by('nombre','pk')
    if q:
        clientes = clientes.filter(Q(nombre__icontains=q)|Q(correo__icontains=q)|Q(telefono__icontains=q))
    page = Paginator(clientes, 20).get_page(request.GET.get('page'))
    return render(request, 'clientes/lista.html', {'page': page, 'q': q})

@login_required
@permission_required('clientes_app.add_cliente', raise_exception=True)
def crear(request):
    form = ClienteForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Cliente registrado.')
        return redirect('clientes_lista')
    return render(request, 'clientes/form.html', {'form': form, 'titulo': 'Nuevo cliente'})

@login_required
@permission_required('clientes_app.change_cliente', raise_exception=True)
def editar(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    anterior = cliente.telefono
    form = ClienteForm(request.POST if request.method == 'POST' else None, instance=cliente)
    if request.method == 'POST' and form.is_valid():
        cliente = form.save(commit=False)
        if cliente.telefono != anterior:
            cliente.consentimiento_whatsapp = None
            cliente.evidencia_consentimiento = ''
            cliente.baja_whatsapp = timezone.now()
        cliente.save()
        messages.success(request, 'Cliente actualizado.')
        return redirect('clientes_lista')
    return render(request, 'clientes/form.html', {'form': form, 'titulo': 'Editar cliente'})

@login_required
@permission_required('clientes_app.change_cliente', raise_exception=True)
def consentimiento(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    form = ConsentimientoForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        if not cliente.telefono:
            form.add_error(None, 'Registre primero un número válido.')
        else:
            cliente.consentimiento_whatsapp = timezone.now()
            cliente.evidencia_consentimiento = form.cleaned_data['evidencia']
            cliente.baja_whatsapp = None
            cliente.save(update_fields=['consentimiento_whatsapp','evidencia_consentimiento','baja_whatsapp'])
            messages.success(request, 'Consentimiento registrado.')
            return redirect('clientes_lista')
    return render(request, 'clientes/form.html', {'form': form, 'titulo': 'Consentimiento: ' + cliente.nombre})

@login_required
@permission_required('clientes_app.change_cliente', raise_exception=True)
@require_POST
def baja(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    cliente.baja_whatsapp = timezone.now()
    cliente.save(update_fields=['baja_whatsapp'])
    messages.success(request, 'Mensajes comerciales desactivados.')
    return redirect('clientes_lista')
