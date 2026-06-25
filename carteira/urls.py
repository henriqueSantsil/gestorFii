
from django.urls import path
from . import views

urlpatterns = [

    path('', views.dashboard, name='dashboard'),
  
    path('ativos/', views.lista_ativos, name='lista_ativos'),
    
    path('ativos/novo/', views.novo_ativo, name='novo_ativo'),

    path('transacoes/nova/', views.nova_transacao, name='nova_transacao'),

    path('proventos/novo/', views.novo_provento, name='novo_provento'),

    path('api/cotacao/<str:ticker>/', views.api_cotacao, name='api_cotacao'),

    path('registrar/', views.registrar, name='registrar'),
]