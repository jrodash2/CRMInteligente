from django.contrib import admin
from .models import Plantilla, Mensaje

@admin.register(Plantilla)
class PlantillaAdmin(admin.ModelAdmin):
    list_display = ('nombre','idioma','activa')
    search_fields = ('nombre',)

@admin.register(Mensaje)
class MensajeAdmin(admin.ModelAdmin):
    list_display = ('numero','direccion','estado','programado')
    list_filter = ('direccion','estado')
    search_fields = ('numero','meta_id')
    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj=None):
        return False
    def has_delete_permission(self, request, obj=None):
        return False
