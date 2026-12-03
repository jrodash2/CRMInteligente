from django.urls import path
from . import views
urlpatterns=[path('',views.panel,name='automatizaciones_panel'),path('tarea/<int:pk>/',views.editar,name='automatizaciones_editar'),path('informes/',views.informes,name='automatizaciones_informes')]
