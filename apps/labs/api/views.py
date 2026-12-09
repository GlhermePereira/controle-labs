from django.contrib.auth import authenticate
from rest_framework import status as codigo_http
from rest_framework import viewsets as conjuntos_visoes
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.permissions import DjangoModelPermissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema

from apps.core.erros import ErroRegraNegocio
from apps.labs.models import Professor, Sala, UsoSala
from apps.labs.servicos import ServicoUso
from .serializers import (
    SerializadorInicioUso,
    SerializadorCredenciais,
    SerializadorErro,
    SerializadorProfessor,
    SerializadorSala,
    SerializadorToken,
    SerializadorUsoSala,
)


class VisaoTokenEmail(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        request=SerializadorCredenciais,
        responses={200: SerializadorToken, 401: SerializadorErro},
    )
    def post(self, requisicao):
        operador = authenticate(
            requisicao,
            username=requisicao.data.get("email"),
            password=requisicao.data.get("senha"),
        )
        if not operador:
            return Response(
                {
                    "erro": "Não foi possível autenticar.",
                    "detalhes": {"credenciais": ["E-mail ou senha inválidos."]},
                },
                status=codigo_http.HTTP_401_UNAUTHORIZED,
            )
        token_atualizacao = RefreshToken.for_user(operador)
        return Response({
            "access": str(token_atualizacao.access_token),
            "refresh": str(token_atualizacao),
        })


class ConjuntoVisoesSala(conjuntos_visoes.ModelViewSet):
    queryset = Sala.objects.all()
    serializer_class = SerializadorSala
    permission_classes = [DjangoModelPermissions]
    lookup_url_kwarg = "id_sala"

    def get_queryset(self):
        salas = super().get_queryset()
        situacao = self.request.query_params.get("status")
        if situacao:
            salas = salas.filter(status=situacao)
        return salas

    def destroy(self, requisicao, *argumentos, **opcoes):
        sala = self.get_object()
        if sala.usos.exists():
            sala.ativo = False
            sala.save(update_fields=["ativo", "atualizado_em"])
            return Response(status=codigo_http.HTTP_204_NO_CONTENT)
        return super().destroy(requisicao, *argumentos, **opcoes)

    @action(detail=True, methods=["post"])
    def manutencao(self, requisicao, id_sala=None):
        sala = self.get_object()
        try:
            sala.alternar_manutencao()
            return Response(SerializadorSala(sala).data)
        except ErroRegraNegocio as erro:
            return Response(
                {"erro": "Não foi possível alterar a manutenção.", "detalhes": {"sala": str(erro)}},
                status=codigo_http.HTTP_400_BAD_REQUEST,
            )


class ConjuntoVisoesProfessor(conjuntos_visoes.ModelViewSet):
    queryset = Professor.objects.all()
    serializer_class = SerializadorProfessor
    permission_classes = [DjangoModelPermissions]
    lookup_url_kwarg = "id_professor"

    def destroy(self, requisicao, *argumentos, **opcoes):
        professor = self.get_object()
        if professor.usos.exists():
            professor.ativo = False
            professor.save(update_fields=["ativo", "atualizado_em"])
            return Response(status=codigo_http.HTTP_204_NO_CONTENT)
        return super().destroy(requisicao, *argumentos, **opcoes)


class ConjuntoVisoesUso(conjuntos_visoes.ReadOnlyModelViewSet):
    queryset = UsoSala.objects.select_related("sala", "professor").all()
    serializer_class = SerializadorUsoSala
    permission_classes = [DjangoModelPermissions]
    lookup_url_kwarg = "id_uso"

    def get_queryset(self):
        usos = super().get_queryset()
        situacao = self.request.query_params.get("status_uso")
        if situacao:
            usos = usos.filter(status_uso=situacao)
        return usos

    @action(detail=False, methods=["post"])
    def iniciar(self, requisicao):
        serializador = SerializadorInicioUso(data=requisicao.data)
        serializador.is_valid(raise_exception=True)
        try:
            uso = ServicoUso.iniciar(
                serializador.validated_data["sala"],
                serializador.validated_data["professor"],
                requisicao.user,
            )
            return Response(SerializadorUsoSala(uso).data, status=codigo_http.HTTP_201_CREATED)
        except ErroRegraNegocio as erro:
            return Response(
                {"erro": "Não foi possível iniciar o uso.", "detalhes": {"uso": str(erro)}},
                status=codigo_http.HTTP_400_BAD_REQUEST,
            )

    @action(detail=True, methods=["post"])
    def encerrar(self, requisicao, id_uso=None):
        uso = self.get_object()
        try:
            uso = ServicoUso.encerrar(uso, requisicao.data.get("observacao", "").strip())
            return Response(SerializadorUsoSala(uso).data)
        except ErroRegraNegocio as erro:
            return Response(
                {"erro": "Não foi possível encerrar o uso.", "detalhes": {"uso": str(erro)}},
                status=codigo_http.HTTP_400_BAD_REQUEST,
            )
