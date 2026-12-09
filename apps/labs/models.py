from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.core.erros import ErroRegraNegocio
from apps.core.models import EntidadeBase


class GerenciadorOperador(BaseUserManager):
    def create_user(self, email: str, password: str | None = None, **campos_adicionais):
        if not email:
            raise ValueError("O e-mail é obrigatório.")
        operador = self.model(
            email=self.normalize_email(email),
            **campos_adicionais,
        )
        operador.set_password(password)
        operador.save(using=self._db)
        return operador

    def create_superuser(self, email: str, password: str | None = None, **campos_adicionais):
        campos_adicionais.setdefault("is_staff", True)
        campos_adicionais.setdefault("is_superuser", True)
        return self.create_user(email, password, **campos_adicionais)


class OperadorAlmoxarifado(AbstractBaseUser, PermissionsMixin, EntidadeBase):
    email = models.EmailField(unique=True)
    nome = models.CharField(max_length=120)
    is_staff = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    objects = GerenciadorOperador()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nome"]

    def exibir_resumo(self) -> str:
        return f"{self.nome} ({self.email})"

    def pode_operar(self) -> bool:
        return self.ativo and self.is_active


class TipoSala(EntidadeBase):
    nome = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ["nome"]

    def save(self, *args, **kwargs):
        nome_normalizado = " ".join(self.nome.split())
        if nome_normalizado != self.nome:
            self.nome = nome_normalizado
            campos_atualizados = kwargs.get("update_fields")
            if campos_atualizados is not None:
                kwargs["update_fields"] = {*campos_atualizados, "nome"}
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.nome

    def exibir_resumo(self) -> str:
        return self.nome


class Sala(EntidadeBase):
    class Situacao(models.TextChoices):
        DISPONIVEL = "DISPONIVEL", "Disponível"
        EM_USO = "EM_USO", "Em Uso"
        MANUTENCAO = "MANUTENCAO", "Em Manutenção"

    codigo = models.CharField(max_length=20, unique=True)
    tipo = models.ForeignKey(TipoSala, on_delete=models.PROTECT, related_name="salas")
    capacidade = models.PositiveIntegerField()
    status = models.CharField(
        max_length=20,
        choices=Situacao.choices,
        default=Situacao.DISPONIVEL,
    )

    class Meta:
        ordering = ["codigo"]

    def exibir_resumo(self) -> str:
        return f"{self.codigo} — {self.get_status_display()}"

    def pode_operar(self) -> bool:
        return super().pode_operar() and self.status == self.Situacao.DISPONIVEL

    def iniciar_uso(self) -> None:
        if not self.ativo:
            raise ErroRegraNegocio("A sala está inativa.")
        if self.status != self.Situacao.DISPONIVEL:
            raise ErroRegraNegocio(f"A sala {self.codigo} não está disponível no momento.")
        self.status = self.Situacao.EM_USO
        self.save(update_fields=["status", "atualizado_em"])

    def encerrar_uso(self) -> None:
        if self.status != self.Situacao.EM_USO:
            raise ErroRegraNegocio("A sala não está em uso.")
        self.status = self.Situacao.DISPONIVEL
        self.save(update_fields=["status", "atualizado_em"])

    def alternar_manutencao(self) -> None:
        if self.status == self.Situacao.EM_USO:
            raise ErroRegraNegocio("Não é possível colocar em manutenção uma sala em uso.")
        self.status = (
            self.Situacao.DISPONIVEL
            if self.status == self.Situacao.MANUTENCAO
            else self.Situacao.MANUTENCAO
        )
        self.save(update_fields=["status", "atualizado_em"])


class Professor(EntidadeBase):
    matricula = models.CharField(max_length=20, unique=True)
    nome = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    area = models.CharField(max_length=80, default="ADS")

    class Meta:
        ordering = ["nome"]

    def exibir_resumo(self) -> str:
        return f"{self.nome} — {self.matricula}"


class UsoSala(EntidadeBase):
    class Situacao(models.TextChoices):
        EM_ANDAMENTO = "EM_ANDAMENTO", "Em andamento"
        ENCERRADO = "ENCERRADO", "Encerrado"

    sala = models.ForeignKey(Sala, on_delete=models.PROTECT, related_name="usos")
    professor = models.ForeignKey(Professor, on_delete=models.PROTECT, related_name="usos")
    operador = models.ForeignKey(
        OperadorAlmoxarifado,
        on_delete=models.PROTECT,
        related_name="usos_registrados",
    )
    entrada_em = models.DateTimeField(default=timezone.now)
    saida_em = models.DateTimeField(null=True, blank=True)
    status_uso = models.CharField(
        max_length=20,
        choices=Situacao.choices,
        default=Situacao.EM_ANDAMENTO,
    )
    observacao = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-entrada_em"]

    def encerrar(self, observacao: str = "") -> None:
        if self.status_uso != self.Situacao.EM_ANDAMENTO:
            raise ErroRegraNegocio("Este uso já foi encerrado.")
        self.status_uso = self.Situacao.ENCERRADO
        self.saida_em = timezone.now()
        self.observacao = observacao
        self.save(update_fields=["status_uso", "saida_em", "observacao", "atualizado_em"])
        self.sala.encerrar_uso()

    def exibir_resumo(self) -> str:
        return f"{self.sala.codigo} — {self.professor.nome}"
