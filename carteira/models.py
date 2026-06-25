# No arquivo: carteira/models.py

from django.db import models
from django.contrib.auth.models import User

class Ativo(models.Model):
    """
    Modelo que representa um FII ou título na carteira do investidor.
    """
    # Relacionamento: cada ativo pertence a um único usuário (investidor)
    # on_delete=models.CASCADE significa que se o usuário for apagado, os ativos dele também serão.
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # CharField é usado para textos curtos.
    ticker = models.CharField(max_length=10, help_text="Ex: GARE11")
    tipo = models.CharField(max_length=50, help_text="Ex: FII, Renda Fixa")
    setor = models.CharField(max_length=50, help_text="Ex: Papel, Galpão Logístico")

    # A função __str__ define como o objeto será exibido no painel de administração e nas telas
    def __str__(self):
        return f"{self.ticker} - {self.tipo}"


class Transacao(models.Model):
    """
    Modelo que registra as compras e vendas de cotas de um ativo.
    """
    TIPO_OPERACOES = [
        ('C', 'Compra'),
        ('V', 'Venda'),
    ]

    # Relacionamentos: a transação pertence a um ativo e a um usuário
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    ativo = models.ForeignKey(Ativo, on_delete=models.CASCADE)
    
    tipo_operacao = models.CharField(max_length=1, choices=TIPO_OPERACOES)
    data = models.DateField()
    quantidade = models.PositiveIntegerField()
    # DecimalField é o tipo correto (e seguro) para lidar com dinheiro em bancos de dados
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.get_tipo_operacao_display()} | {self.quantidade} cotas de {self.ativo.ticker}"


class Provento(models.Model):
    """
    Modelo que registra os rendimentos recebidos (Dividendos ou JCP).
    """
    TIPO_PROVENTOS = [
        ('D', 'Dividendo'),
        ('J', 'Juros sobre Capital Próprio (JCP)'),
    ]

    ativo = models.ForeignKey(Ativo, on_delete=models.CASCADE)
    tipo_provento = models.CharField(max_length=1, choices=TIPO_PROVENTOS)
    data = models.DateField()
    valor = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.get_tipo_provento_display()} de {self.ativo.ticker} - R$ {self.valor}"