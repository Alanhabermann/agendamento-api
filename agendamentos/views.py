import json
from datetime import timedelta

from django.http import JsonResponse
from django.utils import timezone
from django.middleware.csrf import get_token
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_GET, require_POST

from .models import Agendamento, Profissional, Servico


def montar_profissional(profissional):
    return {
        "id": profissional.id,
        "nome": profissional.nome,
        "especialidade": profissional.especialidade,
        "ativo": profissional.ativo,
    }


def montar_servico(servico):
    return {
        "id": servico.id,
        "nome": servico.nome,
        "duracao_minutos": servico.duracao_minutos,
        "preco": str(servico.preco),
        "ativo": servico.ativo,
    }


def montar_agendamento(agendamento):
    return {
        "id": agendamento.id,
        "cliente": agendamento.cliente.username,
        "profissional": agendamento.profissional.nome,
        "servico": agendamento.servico.nome,
        "inicio": agendamento.inicio.isoformat(),
        "fim": agendamento.fim.isoformat(),
        "status": agendamento.status,
    }


@require_GET
def listar_profissionais(request):
    lista = []
    for profissional in Profissional.objects.filter(ativo=True):
        lista.append(montar_profissional(profissional))
    return JsonResponse(lista, safe=False)


@require_GET
def listar_servicos(request):
    lista = []
    for servico in Servico.objects.filter(ativo=True):
        lista.append(montar_servico(servico))
    return JsonResponse(lista, safe=False)


@require_GET
def listar_agendamentos(request):
    if not request.user.is_authenticated:
        return JsonResponse({"erro": "precisa estar logado"}, status=401)

    lista = []
    # select_related busca cliente, profissional e servico na mesma
    # consulta, em vez de uma consulta extra para cada agendamento
    meus = Agendamento.objects.filter(cliente=request.user).select_related(
        "cliente", "profissional", "servico"
    )
    for agendamento in meus:
        lista.append(montar_agendamento(agendamento))
    return JsonResponse(lista, safe=False)


@require_GET
def pegar_token_csrf(request):
    # quem for chamar a API pega o token aqui e manda no cabecalho
    # X-CSRFToken ao criar agendamento, provando que o pedido veio
    # do proprio site e nao de outro site usando o login da pessoa
    return JsonResponse({"csrf_token": get_token(request)})


@require_POST
def criar_agendamento(request):
    if not request.user.is_authenticated:
        return JsonResponse({"erro": "precisa estar logado"}, status=401)

    try:
        dados = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"erro": "json invalido"}, status=400)

    # o corpo precisa ser um objeto com os campos certos
    if not isinstance(dados, dict):
        return JsonResponse({"erro": "dados invalidos"}, status=400)
    profissional_id = dados.get("profissional_id")
    servico_id = dados.get("servico_id")
    if not isinstance(profissional_id, int) or not isinstance(servico_id, int):
        return JsonResponse({"erro": "id invalido"}, status=400)
    if not isinstance(dados.get("inicio"), str):
        return JsonResponse({"erro": "data invalida"}, status=400)

    profissional = get_object_or_404(
        Profissional, id=profissional_id, ativo=True
    )
    servico = get_object_or_404(Servico, id=servico_id, ativo=True)
    inicio = parse_datetime(dados.get("inicio", ""))

    if inicio is None or timezone.is_naive(inicio):
        return JsonResponse({"erro": "data invalida"}, status=400)
    if inicio < timezone.now():
        return JsonResponse({"erro": "horario no passado"}, status=400)

    # quem decide o fim e o servidor, pela duracao do servico
    fim = inicio + timedelta(minutes=servico.duracao_minutos)

    # ve se ja tem alguem nesse horario com esse profissional
    ocupados = Agendamento.objects.filter(
        profissional=profissional,
        inicio__lt=fim,
        fim__gt=inicio,
    ).exclude(status=Agendamento.Status.CANCELADO)
    if ocupados.exists():
        return JsonResponse({"erro": "horario ocupado"}, status=409)

    novo = Agendamento.objects.create(
        cliente=request.user,
        profissional=profissional,
        servico=servico,
        inicio=inicio,
        fim=fim,
    )
    return JsonResponse(montar_agendamento(novo), status=201)
