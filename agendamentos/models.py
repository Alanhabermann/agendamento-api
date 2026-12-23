from django.conf import settings
from django.db import models


class Profissional(models.Model):
    nome = models.CharField(max_length=120)
    especialidade = models.CharField(max_length=120, blank=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.nome


class Servico(models.Model):
    nome = models.CharField(max_length=120)
    duracao_minutos = models.PositiveIntegerField(default=30)
    preco = models.DecimalField(max_digits=8, decimal_places=2)
    ativo = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duracao_minutos__gt=0),
                name="servico_duracao_maior_que_zero",
            ),
            models.CheckConstraint(
                condition=models.Q(preco__gte=0),
                name="servico_preco_nao_negativo",
            ),
        ]

    def __str__(self):
        return self.nome


class Agendamento(models.Model):
    class Status(models.TextChoices):
        AGENDADO = "agendado", "Agendado"
        CONFIRMADO = "confirmado", "Confirmado"
        CANCELADO = "cancelado", "Cancelado"
        CONCLUIDO = "concluido", "Concluído"

    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="agendamentos",
    )
    # PROTECT: apagar o profissional nao apaga o historico junto
    profissional = models.ForeignKey(
        Profissional,
        on_delete=models.PROTECT,
        related_name="agendamentos",
    )
    servico = models.ForeignKey(
        Servico,
        on_delete=models.PROTECT,
        related_name="agendamentos",
    )
    inicio = models.DateTimeField()
    fim = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AGENDADO,
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["inicio"]
        indexes = [
            # acelera a consulta da regra anti-conflito
            models.Index(
                fields=["profissional", "inicio", "fim"],
                name="agendamento_prof_horario_idx",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(fim__gt=models.F("inicio")),
                name="agendamento_fim_depois_do_inicio",
            ),
        ]

    def __str__(self):
        return f"{self.cliente} com {self.profissional} em {self.inicio:%d/%m/%Y %H:%M}"
