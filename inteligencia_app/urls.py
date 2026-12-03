from django.urls import path
from . import views
urlpatterns=[
    path('',views.lista,name='ia_lista'),
    path('generar/<int:pk>/',views.generar,name='ia_generar'),
    path('<int:pk>/',views.detalle,name='ia_detalle'),
    path('<int:pk>/revisar/',views.revisar,name='ia_revisar'),
]
