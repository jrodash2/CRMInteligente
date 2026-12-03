from django import forms
from django.utils import timezone
from .models import Cliente

class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ('nombre', 'correo', 'telefono')

class ConsentimientoForm(forms.Form):
    evidencia = forms.CharField(label='Evidencia del consentimiento', widget=forms.Textarea(attrs={'rows': 4}), max_length=4000)
    confirmacion = forms.BooleanField(label='Confirmo que el titular autorizó recibir mensajes comerciales por WhatsApp')

    def clean_evidencia(self):
        return self.cleaned_data['evidencia'].strip()
