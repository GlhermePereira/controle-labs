from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.core.erros import ErroRegraNegocio
from .forms import ProfessorForm, SalaForm
from .models import Professor, Sala, UsoSala
from .servicos import ServicoUso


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
    return render(requisicao, "labs/entrar.html")


@login_required
def painel(requisicao):
    salas = Sala.objects.filter(ativo=True)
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
    })


@login_required
@require_POST
def iniciar_uso(requisicao):
    sala = get_object_or_404(Sala, pk=requisicao.POST.get("sala_id"))
    professor = get_object_or_404(Professor, pk=requisicao.POST.get("professor_id"))
    try:
        ServicoUso.iniciar(sala, professor, requisicao.user)
        messages.success(requisicao, f"Uso da sala {sala.codigo} iniciado.")
    except ErroRegraNegocio as erro:
        messages.error(requisicao, str(erro))
    return redirect("painel")


@login_required
@require_POST
def encerrar_uso(requisicao, id_uso):
    uso = get_object_or_404(
        UsoSala,
        pk=id_uso,
        status_uso=UsoSala.Situacao.EM_ANDAMENTO,
    )
    try:
        ServicoUso.encerrar(uso, requisicao.POST.get("observacao", "").strip())
        messages.success(requisicao, f"Uso da sala {uso.sala.codigo} encerrado.")
    except ErroRegraNegocio as erro:
        messages.error(requisicao, str(erro))
    return redirect("painel")


@login_required
@require_POST
def alternar_manutencao(requisicao, id_sala):
    sala = get_object_or_404(Sala, pk=id_sala)
    try:
        sala.alternar_manutencao()
        messages.success(requisicao, f"Status da sala {sala.codigo} atualizado.")
    except ErroRegraNegocio as erro:
        messages.error(requisicao, str(erro))
    return redirect("painel")


@login_required
def listar_salas(requisicao):
    salas = Sala.objects.all()
    return render(requisicao, "labs/salas.html", {"salas": salas})


@login_required
def criar_sala(requisicao):
    formulario = SalaForm(requisicao.POST or None)
    if requisicao.method == "POST" and formulario.is_valid():
        sala = formulario.save()
        messages.success(requisicao, f"Sala {sala.codigo} criada.")
        return redirect("listar_salas")
    return render(requisicao, "labs/sala_form.html", {
        "formulario": formulario,
        "titulo": "Nova sala",
    })


@login_required
def editar_sala(requisicao, id_sala):
    sala = get_object_or_404(Sala, pk=id_sala)
    formulario = SalaForm(requisicao.POST or None, instance=sala)
    if requisicao.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(requisicao, f"Sala {sala.codigo} atualizada.")
        return redirect("listar_salas")
    return render(requisicao, "labs/sala_form.html", {
        "formulario": formulario,
        "titulo": f"Editar sala — {sala.codigo}",
    })


@login_required
@require_POST
def excluir_sala(requisicao, id_sala):
    sala = get_object_or_404(Sala, pk=id_sala)
    if sala.usos.exists():
        sala.ativo = False
        sala.save(update_fields=["ativo", "atualizado_em"])
        messages.success(requisicao, f"Sala {sala.codigo} inativada por possuir histórico.")
    else:
        sala.delete()
        messages.success(requisicao, f"Sala {sala.codigo} excluída.")
    return redirect("listar_salas")


@login_required
def listar_professores(requisicao):
    professores = Professor.objects.all()
    return render(requisicao, "labs/professores.html", {"professores": professores})


@login_required
def criar_professor(requisicao):
    formulario = ProfessorForm(requisicao.POST or None)
    if requisicao.method == "POST" and formulario.is_valid():
        professor = formulario.save()
        messages.success(requisicao, f"Professor {professor.nome} criado.")
        return redirect("listar_professores")
    return render(requisicao, "labs/professor_form.html", {
        "formulario": formulario,
        "titulo": "Novo professor",
    })


@login_required
def editar_professor(requisicao, id_professor):
    professor = get_object_or_404(Professor, pk=id_professor)
    formulario = ProfessorForm(requisicao.POST or None, instance=professor)
    if requisicao.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(requisicao, f"Professor {professor.nome} atualizado.")
        return redirect("listar_professores")
    return render(requisicao, "labs/professor_form.html", {
        "formulario": formulario,
        "titulo": f"Editar professor — {professor.matricula}",
    })


@login_required
@require_POST
def excluir_professor(requisicao, id_professor):
    professor = get_object_or_404(Professor, pk=id_professor)
    if professor.usos.exists():
        professor.ativo = False
        professor.save(update_fields=["ativo", "atualizado_em"])
        messages.success(requisicao, f"Professor {professor.nome} inativado por possuir histórico.")
    else:
        professor.delete()
        messages.success(requisicao, f"Professor {professor.nome} excluído.")
    return redirect("listar_professores")
