from django.urls import path
from .views import panel
urlpatterns=[path('',panel,name='reportes_panel')]
