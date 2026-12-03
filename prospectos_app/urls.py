from django.urls import path
from . import views
urlpatterns=[
    path('',views.lista,name='prospectos_lista'),
    path('nuevo/',views.crear,name='prospectos_crear'),
    path('importar/',views.importar,name='prospectos_importar'),
    path('plantilla/',views.plantilla,name='prospectos_plantilla'),
    path('<int:pk>/',views.detalle,name='prospectos_detalle'),
    path('<int:pk>/editar/',views.editar,name='prospectos_editar'),
    path('<int:pk>/actividad/',views.actividad,name='prospectos_actividad'),
    path('<int:pk>/convertir/',views.convertir_view,name='prospectos_convertir'),
]
