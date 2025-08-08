from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.core.exceptions import ValidationError
from .models import Agendamento # Importe a model
from .forms import AgendamentoForm
import base64
from django.conf import settings
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import logout
from django.contrib import messages
from django.db import transaction

def custom_logout(request):
    logout(request)
    return redirect('inicio')  # Ou redirecione para onde preferir

def is_admin(user):
    return user.is_authenticated and user.is_staff

def inicio(request):
    return render(request, 'agendamento/inicio.html')

@user_passes_test(is_admin, login_url=settings.LOGIN_URL)
def lista_agendamentos(request):
    agendamentos = Agendamento.objects.all()
    return render(request, 'agendamento/lista_agendamentos.html', {'agendamentos': agendamentos})


def cria_agendamento(request):
    if request.method == 'POST':
        form = AgendamentoForm(request.POST)
        if form.is_valid():
            try:
                # AQUI, o form.save() vai chamar o método save() da sua model,
                # que agora já inclui a validação e o envio do e-mail.
                agendamento = form.save() 
                
                return redirect('inicio')
            except ValidationError as e:
                form.add_error(None, e)
    else:
        form = AgendamentoForm()
    return render(request, 'agendamento/cria_agendamento.html', {'form': form})

def edita_agendamento(request, pk):
    agendamento = get_object_or_404(Agendamento, pk=pk)
    
    if request.method == 'POST':
        form = AgendamentoForm(request.POST, instance=agendamento)
        if form.is_valid():
            form.save() # Se você quiser que e-mail seja enviado na edição, trate isso no save da model
            return redirect('lista_agendamentos')
    else:
        form = AgendamentoForm(instance=agendamento)

    return render(request, 'agendamento/edita_agendamento.html', {'form': form})

def deleta_agendamento(request, pk):
    agendamento = get_object_or_404(Agendamento, pk=pk)
    if request.method == 'POST':
        agendamento.delete()
        return redirect('lista_agendamentos')
    return render(request, 'agendamento/deleta_agendamento.html', {'agendamento': agendamento})

@user_passes_test(is_admin, login_url=settings.LOGIN_URL)
def aceitar_agendamento(request, pk):
    agendamento = get_object_or_404(Agendamento, pk=pk)
    
    try:
        with transaction.atomic():
            # Salva primeiro para garantir que o objeto existe no banco
            agendamento.status = 'aceito'
            agendamento.save()
            
            # Força o envio do email (opcional, pois o save() já deve enviar)
            try:
                agendamento._enviar_email_confirmacao()
                messages.success(request, f"Agendamento de {agendamento.nome} aceito e email enviado com sucesso!")
            except Exception as email_error:
                messages.warning(request, f"Agendamento aceito, mas email não pôde ser enviado: {str(email_error)}")
                
    except Exception as e:
        messages.error(request, f"Erro ao aceitar agendamento: {str(e)}")
    
    return redirect('lista_agendamentos')

@user_passes_test(is_admin, login_url=settings.LOGIN_URL)
def recusar_agendamento(request, pk):
    agendamento = get_object_or_404(Agendamento, pk=pk)
    agendamento.status = 'recusado'
    
    # Para recusar, não precisamos validar a data/hora
    try:
        agendamento.save(force_insert=False, force_update=True)
    except Exception as e:
        messages.error(request, f"Erro ao recusar agendamento: {str(e)}")
        return redirect('lista_agendamentos')
    
    messages.success(request, f"Agendamento de {agendamento.nome} foi recusado.")
    return redirect('lista_agendamentos')

@user_passes_test(is_admin, login_url=settings.LOGIN_URL)
def lista_agendamentos(request):
    agendamentos = Agendamento.objects.all().order_by('-data', '-hora')
    return render(request, 'agendamento/lista_agendamentos.html', {
        'agendamentos': agendamentos
    })