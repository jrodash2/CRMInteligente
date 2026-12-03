from django import forms
from .models import Tarea
from .services import MIN_INTERVALOS

class TareaForm(forms.ModelForm):
    class Meta:
        model=Tarea
        fields=('activa','intervalo_minutos')
    def clean_intervalo_minutos(self):
        n=self.cleaned_data['intervalo_minutos']
        if n<MIN_INTERVALOS[self.instance.codigo]:
            raise forms.ValidationError('Intervalo inferior al permitido para esta tarea.')
        return n
