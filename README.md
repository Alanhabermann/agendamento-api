# Agendamento API

Sistema de agendamento que estou fazendo para aprender Python e Django na prática.

Tem profissionais, serviços e agendamentos. O cliente precisa estar logado
para agendar e o sistema não deixa marcar duas pessoas no mesmo horário
com o mesmo profissional.

## Tecnologias

- Python
- Django
- PostgreSQL (sem configurar, roda com SQLite)
- uv para gerenciar o ambiente e as dependências

## Como rodar

Precisa do [uv](https://docs.astral.sh/uv/) instalado. Depois:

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

### Variáveis de ambiente

Nenhuma é obrigatória para estudar no computador local. As que existem:

- `DJANGO_SECRET_KEY` - chave secreta do Django. Local, sem ela, usa uma
  chave de estudo. Fora do local (DEBUG desligado), o projeto se recusa a
  subir sem ela.
- `DJANGO_DEBUG` - `true` (padrão) ou `false`.
- `DJANGO_ALLOWED_HOSTS` - domínios permitidos, separados por vírgula.
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` - conexão com
  PostgreSQL. Sem `DB_NAME`, roda com SQLite local.

Exemplo no PowerShell (Windows):

```
$env:DJANGO_SECRET_KEY = "sua-chave-secreta"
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
- GET /api/csrf/ - pega o token CSRF para chamar a rota de criar

Para criar um agendamento, precisa estar logado (pelo admin, por exemplo)
e mandar o token CSRF no cabeçalho `X-CSRFToken`, porque a rota exige a
proteção CSRF do Django.

Exemplo de criação (só manda o início; o fim quem calcula é o servidor,
pela duração do serviço):

```json
{
  "profissional_id": 1,
  "servico_id": 1,
  "inicio": "2027-01-10T14:00:00-03:00"
}
```

Respostas possíveis: 201 criado, 400 dado inválido ou horário no passado,
401 sem login, 404 profissional ou serviço não encontrado, 409 horário
ocupado para aquele profissional.

## Testes

```
uv run python manage.py test
```

São 7 testes: listar profissionais, criar sem login, criar logado,
conflito de horário, isolamento entre usuários, id inválido e horário
no passado.

## O que aprendi / onde travei

- A regra anti-conflito: dois horários se cruzam quando o existente começa
  antes de o novo terminar e termina depois de o novo começar.
- Variáveis de ambiente: senha do banco e chave secreta fora do código.
  Travei no começo achando que era para escrever a senha literal no comando.
- O banco PostgreSQL precisa existir antes do migrate; sem criar o banco,
  o erro era "banco de dados agendamento não existe".
- Quem decide o fim do agendamento é o servidor, pela duração do serviço,
  para ninguém bloquear o profissional por horas com um serviço curto.
