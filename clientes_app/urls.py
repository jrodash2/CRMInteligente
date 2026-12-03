from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('clientes/', views.lista, name='clientes_lista'),
    path('clientes/nuevo/', views.crear, name='clientes_crear'),
    path('clientes/<int:pk>/editar/', views.editar, name='clientes_editar'),
    path('clientes/<int:pk>/consentimiento/', views.consentimiento, name='clientes_consentimiento'),
    path('clientes/<int:pk>/baja/', views.baja, name='clientes_baja'),
]
