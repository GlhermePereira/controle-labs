from django.urls import path
from rest_framework.routers import SimpleRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    ConjuntoVisoesProfessor,
    ConjuntoVisoesSala,
    ConjuntoVisoesUso,
    VisaoTokenEmail,
)

roteador = SimpleRouter()
roteador.register("salas", ConjuntoVisoesSala, basename="salas_api")
roteador.register("professores", ConjuntoVisoesProfessor, basename="professores_api")
roteador.register("usos", ConjuntoVisoesUso, basename="usos_api")

urlpatterns = [
    path("autenticacao/token/", VisaoTokenEmail.as_view(), name="obter_token"),
    path(
        "autenticacao/token/atualizar/",
        TokenRefreshView.as_view(),
        name="atualizar_token",
    ),
] + roteador.urls
