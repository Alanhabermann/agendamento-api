# Agendamento API

Projeto que estou fazendo para aprender Python e Django na prática.

É um sistema de agendamento: tem profissionais, serviços e agendamentos.
O cliente precisa estar logado para agendar e o sistema não deixa marcar
duas pessoas no mesmo horário com o mesmo profissional.

## Como rodar

```
uv sync
uv run python manage.py migrate
uv run python manage.py runserver
```

Depois abre http://127.0.0.1:8000/admin/ para cadastrar profissionais e serviços.

## Rotas da API

- GET /api/profissionais/
- GET /api/servicos/
- GET /api/agendamentos/ (precisa login)
- POST /api/agendamentos/criar/ (precisa login)

## Testes

```
uv run python manage.py test
```
