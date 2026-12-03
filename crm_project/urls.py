from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, include

admin.site.site_header = 'CRM Inteligente | Tecnologías de Guatemala'
admin.site.site_title = 'CRM Inteligente'
urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('whatsapp/', include('whatsapp_app.urls')),
    path('campanas/', include('campanas_app.urls')),
    path('prospectos/', include('prospectos_app.urls')),
    path('inteligencia/', include('inteligencia_app.urls')),
    path('correo/', include('correo_app.urls')),
    path('automatizaciones/', include('automatizaciones_app.urls')),
    path('reportes/', include('reportes_app.urls')),
    path('', include('clientes_app.urls')),
]
