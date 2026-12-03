from django import forms
from prospectos_app.models import Prospecto

class VincularForm(forms.Form):
    prospecto=forms.ModelChoiceField(queryset=Prospecto.objects.order_by('nombre','pk'),required=False)
