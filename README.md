# Agendamento API

Sistema de agendamento que estou fazendo para aprender Python e Django na prática.

Tem profissionais, serviços e agendamentos. O cliente precisa estar logado
para agendar e o sistema não deixa marcar duas pessoas no mesmo horário
com o mesmo profissional.

## Tecnologias

- Python
- Django
- PostgreSQL (sem configurar, roda com SQLite)

## Como rodar

```
uv sync
uv run python manage.py migrate
uv run python manage.py runserver
```

Depois abre http://127.0.0.1:8000/admin/ para cadastrar profissionais e serviços.
Para entrar no admin, cria um usuário antes:

```
uv run python manage.py createsuperuser
```

### Com PostgreSQL

Cria um banco chamado `agendamento` e define as variáveis de ambiente:

```
$env:DB_NAME = "agendamento"
$env:DB_USER = "postgres"
$env:DB_PASSWORD = "sua-senha"
uv run python manage.py migrate
```

## Rotas da API

- GET /api/profissionais/ - lista os profissionais ativos
- GET /api/servicos/ - lista os serviços ativos
- GET /api/agendamentos/ - lista meus agendamentos (precisa login)
- POST /api/agendamentos/criar/ - cria um agendamento (precisa login)

Exemplo de criação:

```json
{
  "profissional_id": 1,
  "servico_id": 1,
  "inicio": "2026-12-22T14:00:00-03:00",
  "fim": "2026-12-22T14:30:00-03:00"
}
```

Se o horário já estiver ocupado para aquele profissional, a API responde 409.

## Testes

```
uv run python manage.py test
```
