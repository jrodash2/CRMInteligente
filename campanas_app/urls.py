from django.urls import path
from . import views
urlpatterns = [
    path('',views.lista,name='campanas_lista'),
    path('nueva/',views.crear,name='campanas_crear'),
    path('<int:pk>/',views.detalle,name='campanas_detalle'),
    path('<int:pk>/aprobar/',views.aprobar_view,name='campanas_aprobar'),
    path('<int:pk>/cancelar/',views.cancelar_view,name='campanas_cancelar'),
]
