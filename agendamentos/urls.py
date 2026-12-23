from django.urls import path

from . import views

urlpatterns = [
    path("profissionais/", views.listar_profissionais),
    path("servicos/", views.listar_servicos),
    path("agendamentos/", views.listar_agendamentos),
    path("agendamentos/criar/", views.criar_agendamento),
    path("csrf/", views.pegar_token_csrf),
]
