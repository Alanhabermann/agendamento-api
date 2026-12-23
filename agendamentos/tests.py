import json
from datetime import datetime, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from .models import Agendamento, Profissional, Servico


class AgendamentoApiTests(TestCase):
    def setUp(self):
        self.cliente = get_user_model().objects.create_user(
            username="alan", password="senha-de-teste"
        )
        self.profissional = Profissional.objects.create(
            nome="Nikki", especialidade="Designer"
        )
        self.servico = Servico.objects.create(
            nome="Corte de cabelo",
            duracao_minutos=30,
            preco=Decimal("50.00"),
        )
        # amanha as 14h, para nao cair na regra de horario no passado
        amanha = timezone.localdate() + timedelta(days=1)
        self.inicio = timezone.make_aware(
            datetime(amanha.year, amanha.month, amanha.day, 14, 0)
        )
        self.fim = self.inicio + timedelta(minutes=30)

    def criar(self):
        return self.client.post(
            "/api/agendamentos/criar/",
            data=json.dumps(
                {
                    "profissional_id": self.profissional.id,
                    "servico_id": self.servico.id,
                    "inicio": self.inicio.isoformat(),
                    "fim": self.fim.isoformat(),
                }
            ),
            content_type="application/json",
        )

    def test_lista_profissionais(self):
        resposta = self.client.get("/api/profissionais/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()[0]["nome"], "Nikki")

    def test_criar_sem_login_retorna_401(self):
        resposta = self.criar()
        self.assertEqual(resposta.status_code, 401)

    def test_criar_agendamento_logado_retorna_201(self):
        self.client.force_login(self.cliente)
        resposta = self.criar()
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(Agendamento.objects.count(), 1)

    def test_conflito_de_horario_retorna_409(self):
        self.client.force_login(self.cliente)
        primeira = self.criar()
        self.assertEqual(primeira.status_code, 201)
        resposta = self.criar()
        self.assertEqual(resposta.status_code, 409)

    def test_outro_usuario_nao_ve_meus_agendamentos(self):
        self.client.force_login(self.cliente)
        self.criar()
        outro = get_user_model().objects.create_user(
            username="outro", password="senha-de-teste"
        )
        self.client.force_login(outro)
        resposta = self.client.get("/api/agendamentos/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json(), [])

    def test_id_como_texto_retorna_400(self):
        self.client.force_login(self.cliente)
        resposta = self.client.post(
            "/api/agendamentos/criar/",
            data=json.dumps(
                {
                    "profissional_id": "abc",
                    "servico_id": self.servico.id,
                    "inicio": self.inicio.isoformat(),
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(resposta.status_code, 400)

    def test_horario_no_passado_retorna_400(self):
        self.client.force_login(self.cliente)
        ontem = self.inicio - timedelta(days=2)
        resposta = self.client.post(
            "/api/agendamentos/criar/",
            data=json.dumps(
                {
                    "profissional_id": self.profissional.id,
                    "servico_id": self.servico.id,
                    "inicio": ontem.isoformat(),
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(resposta.status_code, 400)
