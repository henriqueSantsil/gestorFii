# No arquivo: carteira/admin.py

from django.contrib import admin
from .models import Ativo, Transacao, Provento

# Registrando os modelos para aparecerem no painel administrativo
admin.site.register(Ativo)
admin.site.register(Transacao)
admin.site.register(Provento)