from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Ativo, Transacao, Provento
from .forms import AtivoForm, TransacaoForm, ProventoForm
from django.http import JsonResponse
import yfinance as yf
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

@login_required 
def lista_ativos(request):
    meus_ativos = Ativo.objects.filter(usuario=request.user)
    return render(request, 'carteira/lista_ativos.html', {'ativos': meus_ativos})

@login_required
def novo_ativo(request):
    if request.method == 'POST':
        form = AtivoForm(request.POST)
        if form.is_valid():
            ativo = form.save(commit=False)
            ativo.usuario = request.user 
            ativo.save() 
            return redirect('lista_ativos')
    else:
        form = AtivoForm()
    return render(request, 'carteira/form_ativo.html', {'form': form})

@login_required
def nova_transacao(request):
    if request.method == 'POST':
        form = TransacaoForm(request.user, request.POST)
        if form.is_valid():
            transacao = form.save(commit=False)
            transacao.usuario = request.user
            transacao.save()
            return redirect('lista_ativos')
    else:
        form = TransacaoForm(request.user)
    return render(request, 'carteira/form_transacao.html', {'form': form})

@login_required
def novo_provento(request):
    if request.method == 'POST':
        form = ProventoForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            return redirect('lista_ativos')
    else:
        form = ProventoForm(request.user)
    return render(request, 'carteira/form_provento.html', {'form': form})

@login_required
def api_cotacao(request, ticker):
    ticker_b3 = f"{ticker}.SA"
    try:
        ativo_yf = yf.Ticker(ticker_b3)
        dados = ativo_yf.history(period="1d")
        
        if not dados.empty:
            preco_atual = round(dados['Close'].iloc[-1], 2)
            return JsonResponse({'ticker': ticker, 'preco': preco_atual, 'sucesso': True})
        else:
            return JsonResponse({'ticker': ticker, 'erro': 'Sem dados para hoje', 'sucesso': False})
            
    except Exception as e:
        return JsonResponse({'ticker': ticker, 'erro': str(e), 'sucesso': False})

@login_required
def dashboard(request):
    meus_ativos = Ativo.objects.filter(usuario=request.user)
    carteira_calculada = []
    total_investido_geral = 0
    total_proventos_geral = 0 
    
    for ativo in meus_ativos:
        transacoes = Transacao.objects.filter(ativo=ativo).order_by('data')
        proventos = Provento.objects.filter(ativo=ativo) 
        quantidade_atual = 0
        custo_total = 0
        total_proventos_ativo = sum(p.valor for p in proventos) 
        
        for t in transacoes:
            if t.tipo_operacao == 'C':
                quantidade_atual += t.quantidade
                custo_total += float(t.quantidade * t.preco_unitario)
            elif t.tipo_operacao == 'V':
                if quantidade_atual > 0:
                    preco_medio_momento = custo_total / quantidade_atual
                    quantidade_atual -= t.quantidade
                    custo_total -= float(t.quantidade * preco_medio_momento)
        
        if quantidade_atual > 0:
            preco_medio_final = custo_total / quantidade_atual
            total_investido_geral += custo_total
            total_proventos_geral += float(total_proventos_ativo) 
            
            carteira_calculada.append({
                'ativo': ativo,
                'ticker': ativo.ticker,
                'quantidade': quantidade_atual,
                'preco_medio': round(preco_medio_final, 2),
                'total_investido': round(custo_total, 2),
                'total_proventos': round(total_proventos_ativo, 2) 
            })

    contexto = {
        'carteira': carteira_calculada,
        'total_investido_geral': round(total_investido_geral, 2),
        'total_proventos_geral': round(total_proventos_geral, 2) 
    }
    
    return render(request, 'carteira/dashboard.html', contexto)

def registrar(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/registro.html', {'form': form})