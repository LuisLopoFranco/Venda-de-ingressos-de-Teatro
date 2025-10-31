from django import forms
from localflavor.br.forms import BRCPFField
from .models import Peca, Sessao, Area, Poltrona, Ingresso


class CompraForm(forms.Form):
    """Formulário para iniciar a compra de ingresso"""
    cpf = BRCPFField(
        label='CPF do Comprador',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '000.000.000-00',
            'maxlength': '14'
        })
    )
    peca = forms.ModelChoiceField(
        queryset=Peca.objects.filter(ativa=True),
        label='Peça Teatral',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    sessao = forms.ModelChoiceField(
        queryset=Sessao.objects.all(),
        label='Sessão',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    area = forms.ModelChoiceField(
        queryset=Area.objects.all(),
        label='Área',
        widget=forms.Select(attrs={'class': 'form-control'})
    )


class IngressoForm(forms.ModelForm):
    """Formulário para criação de ingresso"""
    class Meta:
        model = Ingresso
        fields = ['peca', 'sessao', 'poltrona']
        widgets = {
            'peca': forms.Select(attrs={'class': 'form-control'}),
            'sessao': forms.Select(attrs={'class': 'form-control'}),
            'poltrona': forms.Select(attrs={'class': 'form-control'}),
        }
