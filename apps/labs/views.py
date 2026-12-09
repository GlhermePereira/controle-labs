from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.core.erros import ErroRegraNegocio
from .forms import ProfessorForm, SalaForm, TipoSalaForm
from .models import Professor, Sala, TipoSala, UsoSala
from .permissoes import nome_perfil, pode_administrar, pode_movimentar
from .servicos import ServicoUso


def _bloquear_sem_permissao(requisicao, destino, mensagem):
    messages.error(requisicao, mensagem)
    return redirect(destino)


def entrar(requisicao):
    if requisicao.user.is_authenticated:
        return redirect("painel")
    if requisicao.method == "POST":
        operador = authenticate(
            requisicao,
            username=requisicao.POST.get("email"),
            password=requisicao.POST.get("senha"),
        )
        if operador:
            login(requisicao, operador)
            return redirect("painel")
        messages.error(requisicao, "E-mail ou senha inválidos.")
    return render(requisicao, "labs/entrar.html", {
        "usuarios_teste": [
            ("administrador@fatec.sp.gov.br", "Fatec@2026", "Administrador"),
            ("operador@fatec.sp.gov.br", "Fatec@2026", "Coordenador"),
            ("consulta@fatec.sp.gov.br", "Fatec@2026", "Consulta"),
        ],
    })


@login_required
def painel(requisicao):
    salas = Sala.objects.filter(ativo=True).select_related("tipo")
    usos = UsoSala.objects.filter(
        status_uso=UsoSala.Situacao.EM_ANDAMENTO
    ).select_related("sala", "professor")
    usos_por_sala = {uso.sala_id: uso for uso in usos}
    salas_com_uso = [
        {"sala": sala, "uso": usos_por_sala.get(sala.pk)}
        for sala in salas
    ]

    return render(requisicao, "labs/painel.html", {
        "salas_com_uso": salas_com_uso,
        "professores": Professor.objects.filter(ativo=True),
        "disponiveis": salas.filter(status=Sala.Situacao.DISPONIVEL).count(),
        "em_uso": salas.filter(status=Sala.Situacao.EM_USO).count(),
        "manutencao": salas.filter(status=Sala.Situacao.MANUTENCAO).count(),
        "perfil": nome_perfil(requisicao.user),
        "pode_movimentar": pode_movimentar(requisicao.user),
        "pode_administrar": pode_administrar(requisicao.user),
    })


@login_required
@require_POST
def iniciar_uso(requisicao):
    if not pode_movimentar(requisicao.user):
        return _bloquear_sem_permissao(
            requisicao,
            "painel",
            "Seu perfil permite apenas consultar os registros.",
        )
    sala = get_object_or_404(Sala, pk=requisicao.POST.get("sala_id"))
    professor = get_object_or_404(Professor, pk=requisicao.POST.get("professor_id"))
    try:
        ServicoUso.iniciar(sala, professor, requisicao.user)
        messages.success(
            requisicao,
            f"Uso da sala {sala.codigo} iniciado para {professor.nome}.",
        )
    except ErroRegraNegocio as erro:
        messages.error(requisicao, str(erro))
    return redirect("painel")


@login_required
@require_POST
def encerrar_uso(requisicao, id_uso):
    if not pode_movimentar(requisicao.user):
        return _bloquear_sem_permissao(
            requisicao,
            "painel",
            "Seu perfil permite apenas consultar os registros.",
        )
    uso = get_object_or_404(
        UsoSala,
        pk=id_uso,
        status_uso=UsoSala.Situacao.EM_ANDAMENTO,
    )
    try:
        ServicoUso.encerrar(uso, requisicao.POST.get("observacao", "").strip())
        messages.success(
            requisicao,
            f"Uso da sala {uso.sala.codigo} encerrado com sucesso.",
        )
    except ErroRegraNegocio as erro:
        messages.error(requisicao, str(erro))
    return redirect("painel")


@login_required
@require_POST
def alternar_manutencao(requisicao, id_sala):
    if not pode_movimentar(requisicao.user):
        return _bloquear_sem_permissao(
            requisicao,
            "painel",
            "Seu perfil permite apenas consultar os registros.",
        )
    sala = get_object_or_404(Sala, pk=id_sala)
    try:
        sala.alternar_manutencao()
        if sala.status == Sala.Situacao.MANUTENCAO:
            messages.success(requisicao, f"Sala {sala.codigo} colocada em manutenção.")
        else:
            messages.success(requisicao, f"Sala {sala.codigo} liberada da manutenção.")
    except ErroRegraNegocio as erro:
        messages.error(requisicao, str(erro))
    return redirect("painel")


@login_required
def listar_salas(requisicao):
    salas = Sala.objects.select_related("tipo").all()
    return render(requisicao, "labs/salas.html", {
        "salas": salas,
        "perfil": nome_perfil(requisicao.user),
        "pode_movimentar": pode_movimentar(requisicao.user),
        "pode_administrar": pode_administrar(requisicao.user),
    })


@login_required
def criar_sala(requisicao):
    if not pode_movimentar(requisicao.user):
        return _bloquear_sem_permissao(
            requisicao,
            "listar_salas",
            "Você não possui permissão para cadastrar salas.",
        )
    formulario = SalaForm(requisicao.POST or None)
    if requisicao.method == "POST" and formulario.is_valid():
        sala = formulario.save()
        messages.success(
            requisicao,
            f"Sala {sala.codigo} cadastrada com sucesso. "
            f"{sala.capacidade} lugares disponíveis.",
        )
        return redirect("listar_salas")
    if requisicao.method == "POST":
        messages.error(requisicao, "Não foi possível cadastrar a sala. Corrija os campos destacados.")
    return render(requisicao, "labs/sala_form.html", {
        "formulario": formulario,
        "titulo": "Nova sala",
    })


@login_required
def editar_sala(requisicao, id_sala):
    if not pode_movimentar(requisicao.user):
        return _bloquear_sem_permissao(
            requisicao,
            "listar_salas",
            "Você não possui permissão para editar salas.",
        )
    sala = get_object_or_404(Sala, pk=id_sala)
    valores_anteriores = {
        "codigo": sala.codigo,
        "tipo": sala.tipo.nome,
        "capacidade": sala.capacidade,
    }
    formulario = SalaForm(requisicao.POST or None, instance=sala)
    if requisicao.method == "POST" and formulario.is_valid():
        formulario.save()
        alteracoes = []
        if valores_anteriores["codigo"] != sala.codigo:
            alteracoes.append(
                f"Código alterado de {valores_anteriores['codigo']} para {sala.codigo}."
            )
        if valores_anteriores["tipo"] != sala.tipo.nome:
            alteracoes.append(
                f"Tipo alterado de {valores_anteriores['tipo']} para {sala.tipo.nome}."
            )
        if valores_anteriores["capacidade"] != sala.capacidade:
            alteracoes.append(
                f"Capacidade alterada de {valores_anteriores['capacidade']} "
                f"para {sala.capacidade} lugares."
            )
        mensagem = f"Sala {sala.codigo} atualizada com sucesso."
        if alteracoes:
            mensagem = f"{mensagem} {' '.join(alteracoes)}"
        else:
            mensagem = f"Sala {sala.codigo}: nenhuma alteração foi necessária."
        messages.success(requisicao, mensagem)
        return redirect("listar_salas")
    if requisicao.method == "POST":
        messages.error(requisicao, "Não foi possível atualizar a sala. Corrija os campos destacados.")
    return render(requisicao, "labs/sala_form.html", {
        "formulario": formulario,
        "titulo": f"Editar sala — {valores_anteriores['codigo']}",
    })


@login_required
@require_POST
def excluir_sala(requisicao, id_sala):
    if not pode_administrar(requisicao.user):
        return _bloquear_sem_permissao(
            requisicao,
            "listar_salas",
            "Somente o perfil Administrador pode excluir ou inativar salas.",
        )
    sala = get_object_or_404(Sala, pk=id_sala)
    if sala.usos.exists():
        sala.ativo = False
        sala.save(update_fields=["ativo", "atualizado_em"])
        messages.success(
            requisicao,
            f"Sala {sala.codigo} inativada pois possui histórico vinculado.",
        )
    else:
        codigo = sala.codigo
        sala.delete()
        messages.success(requisicao, f"Sala {codigo} excluída permanentemente.")
    return redirect("listar_salas")


@login_required
def listar_tipos_sala(requisicao):
    tipos = TipoSala.objects.annotate(quantidade_salas=Count("salas"))
    return render(requisicao, "labs/tipos_sala.html", {
        "tipos": tipos,
        "perfil": nome_perfil(requisicao.user),
        "pode_movimentar": pode_movimentar(requisicao.user),
        "pode_administrar": pode_administrar(requisicao.user),
    })


@login_required
def criar_tipo_sala(requisicao):
    if not pode_movimentar(requisicao.user):
        return _bloquear_sem_permissao(
            requisicao,
            "listar_tipos_sala",
            "Você não possui permissão para cadastrar tipos de sala.",
        )
    formulario = TipoSalaForm(requisicao.POST or None)
    if requisicao.method == "POST" and formulario.is_valid():
        tipo = formulario.save()
        messages.success(requisicao, f"Tipo de sala {tipo.nome} cadastrado com sucesso.")
        return redirect("listar_tipos_sala")
    if requisicao.method == "POST":
        messages.error(
            requisicao,
            "Não foi possível cadastrar o tipo de sala. Corrija os campos destacados.",
        )
    return render(requisicao, "labs/tipo_sala_form.html", {
        "formulario": formulario,
        "titulo": "Novo tipo de sala",
    })


@login_required
def editar_tipo_sala(requisicao, id_tipo):
    if not pode_movimentar(requisicao.user):
        return _bloquear_sem_permissao(
            requisicao,
            "listar_tipos_sala",
            "Você não possui permissão para editar tipos de sala.",
        )
    tipo = get_object_or_404(TipoSala, pk=id_tipo)
    nome_anterior = tipo.nome
    ativo_anterior = tipo.ativo
    formulario = TipoSalaForm(requisicao.POST or None, instance=tipo)
    if requisicao.method == "POST" and formulario.is_valid():
        formulario.save()
        alteracoes = []
        if nome_anterior != tipo.nome:
            alteracoes.append(f"Nome alterado de {nome_anterior} para {tipo.nome}.")
        if ativo_anterior != tipo.ativo:
            situacao = "ativado" if tipo.ativo else "inativado"
            alteracoes.append(f"Tipo de sala {tipo.nome} {situacao}.")
        mensagem = f"Tipo de sala {tipo.nome} atualizado com sucesso."
        if alteracoes:
            mensagem = f"{mensagem} {' '.join(alteracoes)}"
        else:
            mensagem = f"Tipo de sala {tipo.nome}: nenhuma alteração foi necessária."
        messages.success(requisicao, mensagem)
        return redirect("listar_tipos_sala")
    if requisicao.method == "POST":
        messages.error(
            requisicao,
            "Não foi possível atualizar o tipo de sala. Corrija os campos destacados.",
        )
    return render(requisicao, "labs/tipo_sala_form.html", {
        "formulario": formulario,
        "titulo": f"Editar tipo — {tipo.nome}",
    })


@login_required
@require_POST
def excluir_tipo_sala(requisicao, id_tipo):
    if not pode_administrar(requisicao.user):
        return _bloquear_sem_permissao(
            requisicao,
            "listar_tipos_sala",
            "Somente o perfil Administrador pode excluir ou inativar tipos de sala.",
        )
    tipo = get_object_or_404(TipoSala, pk=id_tipo)
    nome = tipo.nome
    quantidade_salas = tipo.salas.count()
    if quantidade_salas:
        tipo.ativo = False
        tipo.save(update_fields=["ativo", "atualizado_em"])
        messages.success(
            requisicao,
            f"Tipo de sala {nome} inativado; {quantidade_salas} "
            f"{'sala vinculada' if quantidade_salas == 1 else 'salas vinculadas'}.",
        )
        return redirect("listar_tipos_sala")
    try:
        tipo.delete()
    except ProtectedError:
        quantidade_salas = tipo.salas.count()
        tipo.ativo = False
        tipo.save(update_fields=["ativo", "atualizado_em"])
        messages.success(
            requisicao,
            f"Tipo de sala {nome} inativado; {quantidade_salas} "
            f"{'sala vinculada' if quantidade_salas == 1 else 'salas vinculadas'}.",
        )
    else:
        messages.success(requisicao, f"Tipo de sala {nome} excluído com sucesso.")
    return redirect("listar_tipos_sala")


@login_required
def listar_professores(requisicao):
    professores = Professor.objects.all()
    return render(requisicao, "labs/professores.html", {
        "professores": professores,
        "perfil": nome_perfil(requisicao.user),
        "pode_movimentar": pode_movimentar(requisicao.user),
        "pode_administrar": pode_administrar(requisicao.user),
    })


@login_required
def criar_professor(requisicao):
    if not pode_movimentar(requisicao.user):
        return _bloquear_sem_permissao(
            requisicao,
            "listar_professores",
            "Você não possui permissão para cadastrar professores.",
        )
    formulario = ProfessorForm(requisicao.POST or None)
    if requisicao.method == "POST" and formulario.is_valid():
        professor = formulario.save()
        messages.success(requisicao, f"Professor {professor.nome} cadastrado com sucesso.")
        return redirect("listar_professores")
    if requisicao.method == "POST":
        messages.error(requisicao, "Não foi possível cadastrar o professor. Corrija os campos destacados.")
    return render(requisicao, "labs/professor_form.html", {
        "formulario": formulario,
        "titulo": "Novo professor",
    })


@login_required
def editar_professor(requisicao, id_professor):
    if not pode_movimentar(requisicao.user):
        return _bloquear_sem_permissao(
            requisicao,
            "listar_professores",
            "Você não possui permissão para editar professores.",
        )
    professor = get_object_or_404(Professor, pk=id_professor)
    valores_anteriores = {
        "matricula": professor.matricula,
        "nome": professor.nome,
        "email": professor.email,
        "area": professor.area,
    }
    formulario = ProfessorForm(requisicao.POST or None, instance=professor)
    if requisicao.method == "POST" and formulario.is_valid():
        formulario.save()
        alteracoes = []
        for campo, rotulo in (
            ("matricula", "Matrícula"),
            ("nome", "Nome"),
            ("email", "E-mail"),
            ("area", "Área"),
        ):
            valor_atual = getattr(professor, campo)
            if valores_anteriores[campo] != valor_atual:
                alteracoes.append(
                    f"{rotulo} alterado de {valores_anteriores[campo]} para {valor_atual}."
                )
        mensagem = f"Professor {professor.nome} atualizado com sucesso."
        if alteracoes:
            mensagem = f"{mensagem} {' '.join(alteracoes)}"
        else:
            mensagem = f"Professor {professor.nome}: nenhuma alteração foi necessária."
        messages.success(requisicao, mensagem)
        return redirect("listar_professores")
    if requisicao.method == "POST":
        messages.error(requisicao, "Não foi possível atualizar o professor. Corrija os campos destacados.")
    return render(requisicao, "labs/professor_form.html", {
        "formulario": formulario,
        "titulo": f"Editar professor — {valores_anteriores['matricula']}",
    })


@login_required
@require_POST
def excluir_professor(requisicao, id_professor):
    if not pode_administrar(requisicao.user):
        return _bloquear_sem_permissao(
            requisicao,
            "listar_professores",
            "Somente o perfil Administrador pode excluir ou inativar professores.",
        )
    professor = get_object_or_404(Professor, pk=id_professor)
    if professor.usos.exists():
        professor.ativo = False
        professor.save(update_fields=["ativo", "atualizado_em"])
        messages.success(
            requisicao,
            f"Professor {professor.nome} inativado pois possui histórico vinculado.",
        )
    else:
        nome = professor.nome
        professor.delete()
        messages.success(requisicao, f"Professor {nome} excluído permanentemente.")
    return redirect("listar_professores")
