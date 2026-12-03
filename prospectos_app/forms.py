from django import forms
from .models import Prospecto, Actividad

class ProspectoForm(forms.ModelForm):
    class Meta:
        model = Prospecto
        exclude = ('cliente','creado','actualizado')
        widgets = {'proximo_contacto':forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d'),'necesidad':forms.Textarea(attrs={'rows':4})}
    def clean_estado(self):
        estado = self.cleaned_data['estado']
        if estado == 'ganado' and not self.instance.cliente_id:
            raise forms.ValidationError('Use la acción Convertir a cliente.')
        if self.instance.pk and Prospecto.objects.filter(pk=self.instance.pk,estado='baja').exists() and estado != 'baja':
            raise forms.ValidationError('La baja no puede revertirse desde este formulario.')
        return estado

class ActividadForm(forms.ModelForm):
    class Meta:
        model = Actividad
        fields = ('canal','detalle')
        widgets = {'detalle':forms.Textarea(attrs={'rows':4})}

class ImportarForm(forms.Form):
    archivo = forms.FileField(label='Archivo Excel (.xlsx)')
    def clean_archivo(self):
        f = self.cleaned_data['archivo']
        if not f.name.lower().endswith('.xlsx') or f.size > 2*1024*1024:
            raise forms.ValidationError('Use un archivo .xlsx de hasta 2 MB.')
        return f
