from django.contrib.auth.models import Permission
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

from apps.labs.models import OperadorAlmoxarifado, Professor, Sala, TipoSala, UsoSala
from apps.labs.permissoes import (
    GRUPO_ADMINISTRADOR,
    GRUPO_CONSULTA,
    GRUPO_COORDENADOR,
    garantir_grupos,
)


class Command(BaseCommand):
    help = "Carrega os dados iniciais do Almoxarifado Fatec Praia Grande."

    def handle(self, *args, **options):
        garantir_grupos()
        administrador = self._grupo(GRUPO_ADMINISTRADOR)
        coordenador = self._grupo(GRUPO_COORDENADOR)
        consulta = self._grupo(GRUPO_CONSULTA)

        permissoes_administrador = Permission.objects.filter(
            codename__in=[
                "add_sala", "change_sala", "delete_sala", "view_sala",
                "add_tiposala", "change_tiposala", "delete_tiposala", "view_tiposala",
                "add_professor", "change_professor", "delete_professor", "view_professor",
                "add_usosala", "change_usosala", "delete_usosala", "view_usosala",
            ]
        )
        administrador.permissions.set(permissoes_administrador)
        coordenador.permissions.set(permissoes_administrador.exclude(codename__startswith="delete_"))
        consulta.permissions.set(
            Permission.objects.filter(
                codename__in=[
                    "view_sala",
                    "view_professor",
                    "view_usosala",
                ]
            )
        )

        usuarios = [
            ("administrador@fatec.sp.gov.br", "Administrador Fatec", "Fatec@2026", administrador),
            ("operador@fatec.sp.gov.br", "Operador da Coordenadoria", "Fatec@2026", coordenador),
            ("consulta@fatec.sp.gov.br", "Consulta Almoxarifado", "Fatec@2026", consulta),
        ]
        for email, nome, senha, grupo in usuarios:
            usuario, criado = OperadorAlmoxarifado.objects.update_or_create(
                email=email,
                defaults={"nome": nome, "ativo": True, "is_active": True, "is_staff": True},
            )
            usuario.set_password(senha)
            usuario.save(update_fields=["password"])
            usuario.groups.set([grupo])

        tipos_por_nome = {}
        for nome in ("Informática", "Redes", "Hardware", "Robótica", "Auditório"):
            tipo, _ = TipoSala.objects.update_or_create(
                nome=nome,
                defaults={"ativo": True},
            )
            tipos_por_nome[nome] = tipo

        salas = [
            ("LAB-01", "Informática", 40, Sala.Situacao.DISPONIVEL),
            ("LAB-02", "Redes", 30, Sala.Situacao.DISPONIVEL),
            ("LAB-03", "Hardware", 20, Sala.Situacao.MANUTENCAO),
            ("LAB-04", "Informática", 35, Sala.Situacao.DISPONIVEL),
            ("LAB-05", "Redes", 24, Sala.Situacao.EM_USO),
            ("LAB-06", "Informática", 28, Sala.Situacao.DISPONIVEL),
        ]
        salas_por_codigo = {}
        for codigo, nome_tipo, capacidade, status in salas:
            sala, _ = Sala.objects.update_or_create(
                codigo=codigo,
                defaults={
                    "tipo": tipos_por_nome[nome_tipo],
                    "capacidade": capacidade,
                    "status": status,
                    "ativo": True,
                },
            )
            salas_por_codigo[codigo] = sala

        professores = [
            ("PROF-101", "Carlos Silva", "carlos.silva@fatec.sp.gov.br", "ADS"),
            ("PROF-102", "Ana Paula Souza", "ana.souza@fatec.sp.gov.br", "Redes"),
            ("PROF-103", "Roberto Mendes", "roberto.mendes@fatec.sp.gov.br", "DSM"),
            ("PROF-104", "Mariana Costa", "mariana.costa@fatec.sp.gov.br", "Gestão"),
        ]
        professores_por_matricula = {}
        for matricula, nome, email, area in professores:
            professor = (
                Professor.objects.filter(matricula=matricula).first()
                or Professor.objects.filter(email=email).first()
            )
            if professor is None:
                professor = Professor.objects.create(
                    matricula=matricula,
                    nome=nome,
                    email=email,
                    area=area,
                    ativo=True,
                )
            else:
                professor.matricula = matricula
                professor.nome = nome
                professor.email = email
                professor.area = area
                professor.ativo = True
                professor.save(
                    update_fields=["matricula", "nome", "email", "area", "ativo", "atualizado_em"]
                )
            professores_por_matricula[matricula] = professor

        operador = OperadorAlmoxarifado.objects.get(email="operador@fatec.sp.gov.br")
        UsoSala.objects.get_or_create(
            sala=salas_por_codigo["LAB-05"],
            professor=professores_por_matricula["PROF-101"],
            operador=operador,
            status_uso=UsoSala.Situacao.EM_ANDAMENTO,
            defaults={"observacao": "Uso demonstrativo em andamento"},
        )
        UsoSala.objects.get_or_create(
            sala=salas_por_codigo["LAB-01"],
            professor=professores_por_matricula["PROF-102"],
            operador=operador,
            status_uso=UsoSala.Situacao.ENCERRADO,
            defaults={"observacao": "Aula concluída"},
        )

        self.stdout.write(self.style.SUCCESS("Dados iniciais carregados com os perfis de acesso."))
        for email, nome, senha, grupo in usuarios:
            self.stdout.write(
                f"{grupo.name}: {email} | Senha: {senha}"
            )

    def _grupo(self, nome):
        return Group.objects.get(name=nome)
