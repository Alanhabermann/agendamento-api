import json

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_datetime
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .models import Agendamento, Profissional, Servico


def profissional_json(profissional):
    return {
        "id": profissional.id,
        "nome": profissional.nome,
        "especialidade": profissional.especialidade,
        "ativo": profissional.ativo,
    }


def servico_json(servico):
    return {
        "id": servico.id,
        "nome": servico.nome,
        "duracao_minutos": servico.duracao_minutos,
        "preco": str(servico.preco),
        "ativo": servico.ativo,
    }


def agendamento_json(agendamento):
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
    profissionais = Profissional.objects.filter(ativo=True)
    return JsonResponse([profissional_json(p) for p in profissionais], safe=False)


@require_GET
def listar_servicos(request):
    servicos = Servico.objects.filter(ativo=True)
    return JsonResponse([servico_json(s) for s in servicos], safe=False)


@require_GET
def listar_agendamentos(request):
    if not request.user.is_authenticated:
        return JsonResponse({"erro": "Faça login para ver seus agendamentos."}, status=401)
    agendamentos = Agendamento.objects.filter(cliente=request.user)
    return JsonResponse([agendamento_json(a) for a in agendamentos], safe=False)


@csrf_exempt
@require_POST
def criar_agendamento(request):
    if not request.user.is_authenticated:
        return JsonResponse({"erro": "Faça login para agendar."}, status=401)

    try:
        dados = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"erro": "JSON inválido."}, status=400)

    profissional = get_object_or_404(Profissional, id=dados.get("profissional_id"), ativo=True)
    servico = get_object_or_404(Servico, id=dados.get("servico_id"), ativo=True)
    inicio = parse_datetime(dados.get("inicio", ""))
    fim = parse_datetime(dados.get("fim", ""))

    if inicio is None or fim is None:
        return JsonResponse({"erro": "Informe inicio e fim em formato ISO."}, status=400)
    if fim <= inicio:
        return JsonResponse({"erro": "O fim precisa ser depois do início."}, status=400)

    conflito = Agendamento.objects.filter(
        profissional=profissional,
        inicio__lt=fim,
        fim__gt=inicio,
    ).exclude(status=Agendamento.Status.CANCELADO).exists()
    if conflito:
        return JsonResponse(
            {"erro": "Esse profissional já tem agendamento nesse horário."},
            status=409,
        )

    agendamento = Agendamento.objects.create(
        cliente=request.user,
        profissional=profissional,
        servico=servico,
        inicio=inicio,
        fim=fim,
    )
    return JsonResponse(agendamento_json(agendamento), status=201)
