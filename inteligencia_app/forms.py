from django import forms
from .models import Borrador

class GenerarForm(forms.Form):
    tipo=forms.ChoiceField(choices=Borrador._meta.get_field('tipo').choices)
    contexto=forms.CharField(required=False,max_length=4000,widget=forms.Textarea(attrs={'rows':5}),help_text='Incluya solo información necesaria y autorizada. Elimine datos personales, secretos y credenciales.')
    confirmar=forms.BooleanField(label='Confirmo que puedo compartir estos datos con el proveedor de IA para elaborar un borrador.')
    def clean(self):
        data=super().clean()
        if data.get('tipo')=='analisis' and not data.get('contexto','').strip():
            self.add_error('contexto','Pegue la respuesta previamente anonimizada.')
        return data

class RevisarForm(forms.Form):
    resultado=forms.CharField(max_length=12000,widget=forms.Textarea(attrs={'rows':15}))
