from django.db import models


class EntidadeBase(models.Model):
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def exibir_resumo(self) -> str:
        raise NotImplementedError

    def pode_operar(self) -> bool:
        return self.ativo
