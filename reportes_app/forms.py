from django import forms
from django.utils import timezone
from datetime import timedelta

class FiltroForm(forms.Form):
    inicio=forms.DateField(widget=forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d'))
    fin=forms.DateField(widget=forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d'))
    def clean(self):
        data=super().clean()
        a,b=data.get('inicio'),data.get('fin')
        if a and b and (b<a or (b-a).days>365):
            raise forms.ValidationError('Seleccione un período válido de hasta 366 días.')
        return data
