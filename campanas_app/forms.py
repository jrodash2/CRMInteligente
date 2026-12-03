from django import forms
from django.utils import timezone
from whatsapp_app.models import Plantilla
from .models import Campana
from .services import elegibles, MAX_DESTINATARIOS

class CampanaForm(forms.ModelForm):
    class Meta:
        model = Campana
        fields = ('nombre','plantilla','programado','destinatarios')
        widgets = {'programado':forms.DateTimeInput(attrs={'type':'datetime-local'},format='%Y-%m-%dT%H:%M'),'destinatarios':forms.SelectMultiple(attrs={'size':12})}
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['plantilla'].queryset = Plantilla.objects.filter(activa=True)
        self.fields['destinatarios'].queryset = elegibles()
        self.fields['destinatarios'].required = True
        self.fields['destinatarios'].help_text = 'Seleccione hasta 100 contactos autorizados.'
        self.fields['programado'].input_formats = ['%Y-%m-%dT%H:%M']
    def clean_destinatarios(self):
        qs = self.cleaned_data['destinatarios']
        if qs.count() > MAX_DESTINATARIOS:
            raise forms.ValidationError('Máximo 100 contactos por campaña.')
        return qs
