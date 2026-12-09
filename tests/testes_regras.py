import pytest
from django.test import Client
from rest_framework.test import APIClient

from apps.core.erros import ErroRegraNegocio
from apps.labs.models import OperadorAlmoxarifado, Professor, Sala, UsoSala
from apps.labs.servicos import ServicoUso


@pytest.fixture
def operador(db):
    return OperadorAlmoxarifado.objects.create_user(
        email="operador@fatec.sp.gov.br",
        password="teste123",
        nome="Operador",
    )


@pytest.fixture
def sala(db):
    return Sala.objects.create(codigo="lab09", tipo=Sala.Tipo.INFORMATICA, capacidade=40)


@pytest.fixture
def professor(db):
    return Professor.objects.create(
        matricula="PROF-102",
        nome="Carlos Silva",
        email="carlos@fatec.sp.gov.br",
    )


@pytest.mark.django_db
def teste_iniciar_e_encerrar_uso(operador, sala, professor):
    uso = ServicoUso.iniciar(sala, professor, operador)
    sala.refresh_from_db()
    assert sala.status == Sala.Situacao.EM_USO
    ServicoUso.encerrar(uso)
    sala.refresh_from_db()
    assert sala.status == Sala.Situacao.DISPONIVEL


@pytest.mark.django_db
def teste_sala_manutencao_bloqueia_uso(operador, sala, professor):
    sala.status = Sala.Situacao.MANUTENCAO
    sala.save()
    with pytest.raises(ErroRegraNegocio):
        ServicoUso.iniciar(sala, professor, operador)


@pytest.mark.django_db
def teste_professor_nao_pode_usar_duas_salas(operador, sala, professor, db):
    outra = Sala.objects.create(codigo="lab10", tipo=Sala.Tipo.REDES, capacidade=30)
    ServicoUso.iniciar(sala, professor, operador)
    with pytest.raises(ErroRegraNegocio):
        ServicoUso.iniciar(outra, professor, operador)


@pytest.mark.django_db
def teste_entrar_web(operador):
    cliente = Client()
    resposta = cliente.post("/entrar/", {"email": operador.email, "senha": "teste123"})
    assert resposta.status_code == 302


@pytest.mark.django_db
def teste_telas_de_cadastro_exigem_sessao(operador):
    cliente = Client()
    assert cliente.get("/salas/").status_code == 302
    cliente.force_login(operador)
    assert cliente.get("/salas/").status_code == 200
    assert cliente.get("/professores/").status_code == 200


@pytest.mark.django_db
def teste_api_autenticada(operador, sala, professor):
    cliente_api = APIClient()
    resposta_token = cliente_api.post(
        "/api/v1/autenticacao/token/",
        {"email": operador.email, "senha": "teste123"},
    )
    assert resposta_token.status_code == 200
    cliente_api.credentials(HTTP_AUTHORIZATION=f"Bearer {resposta_token.data['access']}")
    resposta = cliente_api.post(
        "/api/v1/usos/iniciar/",
        {"sala_id": sala.pk, "professor_id": professor.pk},
    )
    assert resposta.status_code == 201
    assert resposta.data["status_uso"] == UsoSala.Situacao.EM_ANDAMENTO


@pytest.mark.django_db
def teste_rota_api_de_manutencao_em_portugues(operador, sala):
    cliente_api = APIClient()
    cliente_api.force_authenticate(operador)
    resposta = cliente_api.post(f"/api/v1/salas/{sala.pk}/manutencao/")
    assert resposta.status_code == 200
    assert resposta.data["status"] == Sala.Situacao.MANUTENCAO
