from django.contrib import admin

from .models import Agendamento, Profissional, Servico


@admin.register(Profissional)
class ProfissionalAdmin(admin.ModelAdmin):
    list_display = ["nome", "especialidade", "ativo"]
    list_filter = ["ativo"]
    search_fields = ["nome", "especialidade"]


@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    list_display = ["nome", "duracao_minutos", "preco", "ativo"]
    list_filter = ["ativo"]
    search_fields = ["nome"]


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ["cliente", "profissional", "servico", "inicio", "fim", "status"]
    list_filter = ["status", "profissional"]
    search_fields = ["cliente__username"]
