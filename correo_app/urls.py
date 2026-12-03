from django.urls import path
from . import views
urlpatterns=[
    path('',views.lista,name='correo_lista'),
    path('<int:pk>/',views.detalle,name='correo_detalle'),
    path('<int:pk>/vincular/',views.vincular,name='correo_vincular'),
]
