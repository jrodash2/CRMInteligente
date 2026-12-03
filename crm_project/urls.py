from django.contrib import admin
from django.urls import path
from django.views.generic import RedirectView

admin.site.site_header = 'CRM Inteligente | Tecnologías de Guatemala'
admin.site.site_title = 'CRM Inteligente'
urlpatterns = [path('admin/', admin.site.urls), path('', RedirectView.as_view(url='/admin/', permanent=False))]
