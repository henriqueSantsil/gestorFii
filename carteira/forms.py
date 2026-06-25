from django import forms
from .models import Ativo, Transacao, Provento
from django.core.exceptions import ValidationError

class AtivoForm(forms.ModelForm):
    class Meta:
        model = Ativo
        fields = ['ticker', 'tipo', 'setor']
        widgets = {
            'ticker': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: GARE11'}),
            'tipo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: FII'}),
            'setor': forms.TextInput(attrs={'class': 'form-control'}),
        }

class TransacaoForm(forms.ModelForm):
    class Meta:
        model = Transacao
        fields = ['ativo', 'tipo_operacao', 'data', 'quantidade', 'preco_unitario']
        widgets = {
            'ativo': forms.Select(attrs={'class': 'form-select'}),
            'tipo_operacao': forms.Select(attrs={'class': 'form-select'}),
            'data': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'quantidade': forms.NumberInput(attrs={'class': 'form-control'}),
            'preco_unitario': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

    def __init__(self, user, *args, **kwargs):
        super(TransacaoForm, self).__init__(*args, **kwargs)
        self.fields['ativo'].queryset = Ativo.objects.filter(usuario=user)

    def clean(self):
        cleaned_data = super().clean()
        tipo_operacao = cleaned_data.get('tipo_operacao')
        quantidade_desejada = cleaned_data.get('quantidade')
        ativo = cleaned_data.get('ativo')

        if tipo_operacao == 'V' and quantidade_desejada and ativo:
            transacoes_anteriores = Transacao.objects.filter(ativo=ativo)
            saldo_atual = 0
            
            for t in transacoes_anteriores:
                if t.tipo_operacao == 'C':
                    saldo_atual += t.quantidade
                elif t.tipo_operacao == 'V':
                    saldo_atual -= t.quantidade
            
            if quantidade_desejada > saldo_atual:
                self.add_error(
                    'quantidade', 
                    f"Saldo insuficiente! Você possui apenas {saldo_atual} cotas de {ativo.ticker} disponíveis para venda."
                )
        
        return cleaned_data

class ProventoForm(forms.ModelForm):
    class Meta:
        model = Provento
        fields = ['ativo', 'tipo_provento', 'data', 'valor']
        widgets = {
            'ativo': forms.Select(attrs={'class': 'form-select'}),
            'tipo_provento': forms.Select(attrs={'class': 'form-select'}),
            'data': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'valor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

    def __init__(self, user, *args, **kwargs):
        super(ProventoForm, self).__init__(*args, **kwargs)
        self.fields['ativo'].queryset = Ativo.objects.filter(usuario=user)