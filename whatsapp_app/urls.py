from django.urls import path
from . import views
urlpatterns = [path('',views.historial,name='whatsapp_historial'),path('webhook/',views.webhook,name='whatsapp_webhook')]
