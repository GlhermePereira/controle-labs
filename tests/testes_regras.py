import pytest
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import Client
from rest_framework.test import APIClient
from apps.core.erros import ErroRegraNegocio
from apps.labs.models import OperadorAlmoxarifado, Professor, Sala, TipoSala, UsoSala
from apps.labs.permissoes import (
    GRUPO_ADMINISTRADOR,
    GRUPO_CONSULTA,
    GRUPO_COORDENADOR,
    garantir_grupos,
)
from apps.labs.servicos import ServicoUso


@pytest.fixture
def operador(db):
    return OperadorAlmoxarifado.objects.create_superuser(
        email="operador@fatec.sp.gov.br",
        password="teste123",
        nome="Operador",
    )


@pytest.fixture
def tipos_sala(db):
    return {
        nome: TipoSala.objects.create(nome=nome)
        for nome in ("Informática", "Redes", "Hardware")
    }


@pytest.fixture
def sala(tipos_sala):
    return Sala.objects.create(codigo="lab09", tipo=tipos_sala["Informática"], capacidade=40)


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
def teste_professor_nao_pode_usar_duas_salas(operador, sala, professor, tipos_sala):
    outra = Sala.objects.create(codigo="lab10", tipo=tipos_sala["Redes"], capacidade=30)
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
    assert cliente.get("/tipos-sala/").status_code == 302
    cliente.force_login(operador)
    assert cliente.get("/salas/").status_code == 200
    assert cliente.get("/tipos-sala/").status_code == 200
    assert cliente.get("/professores/").status_code == 200


@pytest.mark.django_db
def teste_crud_de_sala_pelo_formulario(operador, tipos_sala):
    cliente = Client()
    cliente.force_login(operador)

    resposta = cliente.post(
        "/salas/nova/",
        {"codigo": "lab99", "tipo": tipos_sala["Redes"].pk, "capacidade": 24},
    )
    assert resposta.status_code == 302
    sala = Sala.objects.get(codigo="LAB99")
    resposta = cliente.get("/salas/")
    assert resposta.status_code == 200
    assert b"LAB99" in resposta.content

    resposta = cliente.post(
        f"/salas/{sala.pk}/editar/",
        {"codigo": "lab99", "tipo": tipos_sala["Redes"].pk, "capacidade": 30},
    )
    assert resposta.status_code == 302
    sala.refresh_from_db()
    assert sala.capacidade == 30

    assert cliente.get(f"/salas/{sala.pk}/excluir/").status_code == 405
    assert Sala.objects.filter(pk=sala.pk).exists()
    resposta = cliente.post(f"/salas/{sala.pk}/excluir/")
    assert resposta.status_code == 302
    assert not Sala.objects.filter(pk=sala.pk).exists()


@pytest.mark.django_db
def teste_crud_de_tipo_sala_pelo_formulario(operador):
    cliente = Client()
    cliente.force_login(operador)

    resposta = cliente.post(
        "/tipos-sala/novo/",
        {"nome": "  Sala   Imersiva  ", "ativo": "on"},
        follow=True,
    )
    assert resposta.status_code == 200
    tipo = TipoSala.objects.get(nome="Sala Imersiva")
    assert b"Tipo de sala Sala Imersiva cadastrado com sucesso." in resposta.content

    resposta = cliente.post(
        "/tipos-sala/novo/",
        {"nome": "sala imersiva", "ativo": "on"},
    )
    assert resposta.status_code == 200
    assert TipoSala.objects.filter(nome__iexact="Sala Imersiva").count() == 1
    assert b"J\xc3\xa1 existe um tipo de sala com este nome." in resposta.content

    resposta = cliente.post(
        f"/tipos-sala/{tipo.pk}/editar/",
        {"nome": "Laboratório Imersivo", "ativo": "on"},
        follow=True,
    )
    assert resposta.status_code == 200
    tipo.refresh_from_db()
    assert tipo.nome == "Laboratório Imersivo"
    assert b"Tipo de sala Laborat\xc3\xb3rio Imersivo atualizado com sucesso." in resposta.content

    assert cliente.get(f"/tipos-sala/{tipo.pk}/excluir/").status_code == 405
    resposta = cliente.post(f"/tipos-sala/{tipo.pk}/excluir/", follow=True)
    assert resposta.status_code == 200
    assert not TipoSala.objects.filter(pk=tipo.pk).exists()
    assert b"Tipo de sala Laborat\xc3\xb3rio Imersivo exclu\xc3\xaddo com sucesso." in resposta.content


@pytest.mark.django_db
def teste_tipo_sala_vinculado_e_inativado_na_exclusao(operador, sala):
    cliente = Client()
    cliente.force_login(operador)

    resposta = cliente.post(f"/tipos-sala/{sala.tipo_id}/excluir/", follow=True)

    sala.refresh_from_db()
    sala.tipo.refresh_from_db()
    assert resposta.status_code == 200
    assert Sala.objects.filter(pk=sala.pk).exists()
    assert not sala.tipo.ativo
    assert b"Tipo de sala Inform\xc3\xa1tica inativado; 1 sala vinculada." in resposta.content


@pytest.mark.django_db
def teste_coordenador_nao_pode_excluir_tipo_sala(db, tipos_sala):
    garantir_grupos()
    coordenador = OperadorAlmoxarifado.objects.create_user(
        email="coordenador.tipos@fatec.sp.gov.br",
        password="teste123",
        nome="Coordenador",
    )
    coordenador.groups.add(Group.objects.get(name=GRUPO_COORDENADOR))
    tipo = tipos_sala["Redes"]
    cliente = Client()
    cliente.force_login(coordenador)

    resposta = cliente.post(f"/tipos-sala/{tipo.pk}/excluir/", follow=True)

    tipo.refresh_from_db()
    assert resposta.status_code == 200
    assert TipoSala.objects.filter(pk=tipo.pk).exists()
    assert tipo.ativo
    assert b"Somente o perfil Administrador pode excluir ou inativar tipos de sala." in resposta.content


@pytest.mark.django_db
def teste_formulario_de_sala_mantem_o_tipo_inativo_atual(operador, sala):
    cliente = Client()
    cliente.force_login(operador)
    sala.tipo.ativo = False
    sala.tipo.save(update_fields=["ativo", "atualizado_em"])

    resposta_edicao = cliente.get(f"/salas/{sala.pk}/editar/")
    resposta_nova = cliente.get("/salas/nova/")

    assert resposta_edicao.status_code == 200
    assert sala.tipo in resposta_edicao.context["formulario"].fields["tipo"].queryset
    assert resposta_nova.status_code == 200
    assert sala.tipo not in resposta_nova.context["formulario"].fields["tipo"].queryset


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
def teste_api_alternar_manutencao_da_sala(operador, sala):
    cliente_api = APIClient()
    cliente_api.force_authenticate(operador)
    resposta = cliente_api.post(f"/api/v1/salas/{sala.pk}/manutencao/")
    assert resposta.status_code == 200
    assert resposta.data["status"] == Sala.Situacao.MANUTENCAO


@pytest.mark.django_db
def teste_mensagem_de_sala_cadastrada(operador, tipos_sala):
    cliente = Client()
    cliente.force_login(operador)

    resposta = cliente.post(
        "/salas/nova/",
        {"codigo": "lab-feedback", "tipo": tipos_sala["Hardware"].pk, "capacidade": 18},
        follow=True,
    )

    assert resposta.status_code == 200
    assert b"Sala LAB-FEEDBACK cadastrada com sucesso" in resposta.content
    assert "18 lugares disponíveis".encode() in resposta.content


@pytest.mark.django_db
def teste_painel_exibe_filtros_e_seletor_acessivel(operador, sala, professor):
    cliente = Client()
    cliente.force_login(operador)

    resposta = cliente.get("/")

    assert resposta.status_code == 200
    assert b'data-filtro="TODAS"' in resposta.content
    assert b'data-filtro="DISPONIVEL"' in resposta.content
    assert b'id="busca-sala"' in resposta.content
    assert b"Professor respons\xc3\xa1vel" in resposta.content
    assert b"Selecione um professor..." in resposta.content
    assert b"onsubmit=" in resposta.content


@pytest.mark.django_db
def teste_edicao_de_sala_descreve_as_alteracoes(operador, sala, tipos_sala):
    cliente = Client()
    cliente.force_login(operador)

    resposta = cliente.post(
        f"/salas/{sala.pk}/editar/",
        {"codigo": "lab09", "tipo": tipos_sala["Redes"].pk, "capacidade": 32},
        follow=True,
    )

    assert resposta.status_code == 200
    sala.refresh_from_db()
    assert sala.capacidade == 32
    assert sala.tipo == tipos_sala["Redes"]
    mensagens = [str(mensagem) for mensagem in resposta.context["messages"]]
    texto_mensagens = " ".join(mensagens)
    assert "Capacidade alterada de 40 para 32 lugares." in texto_mensagens
    assert "Tipo alterado de Informática para Redes." in texto_mensagens


@pytest.mark.django_db
def teste_formulario_sala_exibe_codigo_duplicado(operador, sala, tipos_sala):
    cliente = Client()
    cliente.force_login(operador)

    resposta = cliente.post(
        "/salas/nova/",
        {"codigo": f" {sala.codigo.lower()} ", "tipo": tipos_sala["Redes"].pk, "capacidade": 20},
    )

    assert resposta.status_code == 200
    assert "Já existe uma sala com este código".encode() in resposta.content
    assert "Não foi possível cadastrar a sala".encode() in resposta.content


@pytest.mark.django_db
def teste_registro_inexistente_exibe_pagina_404(operador):
    cliente = Client()
    cliente.force_login(operador)

    resposta = cliente.get("/salas/999999/editar/")

    assert resposta.status_code == 404
    assert "Página não encontrada".encode() in resposta.content
    assert b"Voltar ao painel" in resposta.content


@pytest.mark.django_db
def teste_api_retorna_erro_padronizado(operador):
    cliente_api = APIClient()
    cliente_api.force_authenticate(operador)

    resposta = cliente_api.get("/api/v1/salas/999999/")

    assert resposta.status_code == 404
    assert set(resposta.data) == {"erro", "detalhes"}
    assert resposta.data["erro"] == "O recurso solicitado não foi encontrado."


@pytest.mark.django_db
def teste_login_dos_tres_perfis():
    garantir_grupos()
    perfis = [
        (GRUPO_ADMINISTRADOR, "administrador@fatec.sp.gov.br"),
        (GRUPO_COORDENADOR, "operador@fatec.sp.gov.br"),
        (GRUPO_CONSULTA, "consulta@fatec.sp.gov.br"),
    ]
    for perfil, email in perfis:
        usuario = OperadorAlmoxarifado.objects.create_user(
            email=email,
            password="teste123",
            nome=perfil,
        )
        usuario.groups.add(Group.objects.get(name=perfil))

        cliente = Client()
        resposta = cliente.post("/entrar/", {"email": email, "senha": "teste123"})

        assert resposta.status_code == 302
        assert resposta.url == "/"
        cliente.logout()


@pytest.mark.django_db
def teste_coordenador_nao_pode_excluir_sala(db, sala):
    garantir_grupos()
    coordenador = OperadorAlmoxarifado.objects.create_user(
        email="coordenador.teste@fatec.sp.gov.br",
        password="teste123",
        nome="Coordenador Teste",
    )
    coordenador.groups.add(Group.objects.get(name=GRUPO_COORDENADOR))

    cliente = Client()
    cliente.force_login(coordenador)
    resposta = cliente.post(f"/salas/{sala.pk}/excluir/", follow=True)

    assert resposta.status_code == 200
    assert Sala.objects.filter(pk=sala.pk).exists()
    assert "Somente o perfil Administrador" in resposta.content.decode()


@pytest.mark.django_db
def teste_consulta_nao_pode_criar_sala(db):
    garantir_grupos()
    consulta = OperadorAlmoxarifado.objects.create_user(
        email="consulta.teste@fatec.sp.gov.br",
        password="teste123",
        nome="Consulta Teste",
    )
    consulta.groups.add(Group.objects.get(name=GRUPO_CONSULTA))

    cliente = Client()
    cliente.force_login(consulta)
    resposta = cliente.get("/salas/nova/", follow=True)

    assert resposta.status_code == 200
    assert "Você não possui permissão para cadastrar salas" in resposta.content.decode()
    assert b"Nova sala" not in resposta.content


@pytest.mark.django_db
def teste_carregar_dados_e_execucao_repetida(db):
    call_command("carregar_dados")
    quantidade_usuarios = OperadorAlmoxarifado.objects.count()
    quantidade_salas = Sala.objects.count()
    quantidade_professores = Professor.objects.count()
    quantidade_usos = UsoSala.objects.count()
    quantidade_tipos = TipoSala.objects.count()

    call_command("carregar_dados")

    assert OperadorAlmoxarifado.objects.count() == quantidade_usuarios
    assert Sala.objects.count() == quantidade_salas
    assert Professor.objects.count() == quantidade_professores
    assert UsoSala.objects.count() == quantidade_usos
    assert TipoSala.objects.count() == quantidade_tipos
    assert TipoSala.objects.filter(nome__in=[
        "Informática", "Redes", "Hardware", "Robótica", "Auditório",
    ]).count() == 5
    assert Sala.objects.filter(status=Sala.Situacao.EM_USO).count() >= 1
    assert UsoSala.objects.filter(status_uso=UsoSala.Situacao.ENCERRADO).count() >= 1
