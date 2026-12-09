from django.contrib import admin
from django.urls import include, path
from django.shortcuts import render
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def pagina_erro(requisicao, codigo, titulo, descricao):
    resposta = render(
        requisicao,
        "labs/erro.html",
        {
            "codigo": codigo,
            "titulo": titulo,
            "descricao": descricao,
        },
        status=codigo,
    )
    return resposta


def pagina_400(requisicao, exception=None):
    return pagina_erro(
        requisicao,
        400,
        "Requisição inválida",
        "Os dados enviados não puderam ser processados. Revise as informações e tente novamente.",
    )


def pagina_403(requisicao, exception=None):
    return pagina_erro(
        requisicao,
        403,
        "Acesso negado",
        "Você não possui permissão para acessar esta operação.",
    )


def pagina_404(requisicao, exception=None):
    return pagina_erro(
        requisicao,
        404,
        "Página não encontrada",
        "O registro ou a página solicitada não existe ou não está mais disponível.",
    )


def pagina_500(requisicao):
    return pagina_erro(
        requisicao,
        500,
        "Erro interno",
        "Ocorreu uma falha inesperada. Tente novamente em alguns instantes.",
    )


handler400 = "config.urls.pagina_400"
handler403 = "config.urls.pagina_403"
handler404 = "config.urls.pagina_404"
handler500 = "config.urls.pagina_500"

urlpatterns = [
    path("administracao/", admin.site.urls),
    path("", include("apps.labs.urls")),
    path("api/v1/", include("apps.labs.api.urls")),
    path("api/esquema/", SpectacularAPIView.as_view(), name="esquema"),
    path(
        "api/documentacao/",
        SpectacularSwaggerView.as_view(url_name="esquema"),
        name="documentacao_api",
    ),
]
