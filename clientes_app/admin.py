from django.contrib import admin
from .models import Cliente

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'correo', 'telefono', 'permite_whatsapp')
    search_fields = ('nombre', 'correo', 'telefono')
    readonly_fields = ('creado',)
