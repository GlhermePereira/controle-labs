from django.core.management.base import BaseCommand

from apps.labs.models import OperadorAlmoxarifado, Professor, Sala


class Command(BaseCommand):
    help = "Carrega os dados iniciais do Almoxarifado Fatec Praia Grande."

    def handle(self, *args, **options):
        operador, criado = OperadorAlmoxarifado.objects.get_or_create(
            email="almoxarifado@fatec.sp.gov.br",
            defaults={"nome": "Maria Oliveira"},
        )
        if criado:
            operador.set_password("fatec2026")
            operador.save()

        salas = [
            ("lab09", Sala.Tipo.INFORMATICA, 40),
            ("lab04", Sala.Tipo.INFORMATICA, 35),
            ("lab12", Sala.Tipo.REDES, 25),
            ("lab02", Sala.Tipo.HARDWARE, 20),
            ("lab07", Sala.Tipo.INFORMATICA, 40),
            ("lab15", Sala.Tipo.INFORMATICA, 30),
        ]
        for codigo, tipo, capacidade in salas:
            Sala.objects.get_or_create(codigo=codigo, defaults={"tipo": tipo, "capacidade": capacidade})

        for matricula, nome, email, area in [
            ("PROF-102", "Carlos Silva", "carlos.silva@fatec.sp.gov.br", "ADS"),
            ("PROF-118", "Ana Paula Souza", "ana.souza@fatec.sp.gov.br", "Redes"),
            ("PROF-125", "Roberto Mendes", "roberto.mendes@fatec.sp.gov.br", "DSM"),
        ]:
            Professor.objects.get_or_create(
                matricula=matricula,
                defaults={"nome": nome, "email": email, "area": area},
            )
        self.stdout.write(self.style.SUCCESS("Dados iniciais carregados."))
