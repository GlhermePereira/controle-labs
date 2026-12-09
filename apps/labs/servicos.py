from django.db import transaction

from apps.core.erros import ErroRegraNegocio
from .models import OperadorAlmoxarifado, Professor, Sala, UsoSala


class ServicoUso:
    @staticmethod
    @transaction.atomic
    def iniciar(sala: Sala, professor: Professor, operador: OperadorAlmoxarifado) -> UsoSala:
        sala = Sala.objects.select_for_update().get(pk=sala.pk)
        professor = Professor.objects.select_for_update().get(pk=professor.pk)

        if not sala.ativo:
            raise ErroRegraNegocio("A sala está inativa.")
        if sala.status != Sala.Situacao.DISPONIVEL:
            raise ErroRegraNegocio(f"A sala {sala.codigo} não está disponível no momento.")
        if not professor.ativo:
            raise ErroRegraNegocio("Este professor está inativo.")
        if UsoSala.objects.filter(
            professor=professor,
            status_uso=UsoSala.Situacao.EM_ANDAMENTO,
        ).exists():
            raise ErroRegraNegocio("O professor já está utilizando outra sala.")

        sala.iniciar_uso()
        return UsoSala.objects.create(sala=sala, professor=professor, operador=operador)

    @staticmethod
    @transaction.atomic
    def encerrar(uso: UsoSala, observacao: str = "") -> UsoSala:
        uso = UsoSala.objects.select_for_update().select_related("sala").get(pk=uso.pk)
        uso.encerrar(observacao)
        return uso
