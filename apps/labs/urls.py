from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views as telas

urlpatterns = [
    path("", telas.painel, name="painel"),
    path("entrar/", telas.entrar, name="entrar"),
    path("sair/", LogoutView.as_view(), name="sair"),
    path("usos/iniciar/", telas.iniciar_uso, name="iniciar_uso"),
    path("usos/<int:id_uso>/encerrar/", telas.encerrar_uso, name="encerrar_uso"),
    path("salas/", telas.listar_salas, name="listar_salas"),
    path("salas/nova/", telas.criar_sala, name="criar_sala"),
    path("salas/<int:id_sala>/editar/", telas.editar_sala, name="editar_sala"),
    path("salas/<int:id_sala>/excluir/", telas.excluir_sala, name="excluir_sala"),
    path("salas/<int:id_sala>/manutencao/", telas.alternar_manutencao, name="alternar_manutencao"),
    path("professores/", telas.listar_professores, name="listar_professores"),
    path("professores/novo/", telas.criar_professor, name="criar_professor"),
    path("professores/<int:id_professor>/editar/", telas.editar_professor, name="editar_professor"),
    path("professores/<int:id_professor>/excluir/", telas.excluir_professor, name="excluir_professor"),
]
