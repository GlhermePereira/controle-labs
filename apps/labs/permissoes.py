from django.contrib.auth.models import Group


GRUPO_ADMINISTRADOR = "Administrador"
GRUPO_COORDENADOR = "Coordenador"
GRUPO_CONSULTA = "Consulta"


def garantir_grupos():
    for nome in (GRUPO_ADMINISTRADOR, GRUPO_COORDENADOR, GRUPO_CONSULTA):
        Group.objects.get_or_create(name=nome)


def nome_perfil(usuario):
    if not usuario.is_authenticated:
        return "Consulta"
    if usuario.is_superuser or usuario.groups.filter(name=GRUPO_ADMINISTRADOR).exists():
        return GRUPO_ADMINISTRADOR
    if usuario.groups.filter(name=GRUPO_COORDENADOR).exists():
        return GRUPO_COORDENADOR
    if usuario.groups.filter(name=GRUPO_CONSULTA).exists():
        return GRUPO_CONSULTA
    return "Sem perfil"


def pode_administrar(usuario):
    return usuario.is_authenticated and (
        usuario.is_superuser
        or usuario.groups.filter(name=GRUPO_ADMINISTRADOR).exists()
    )


def pode_movimentar(usuario):
    return usuario.is_authenticated and (
        usuario.is_superuser
        or usuario.groups.filter(name__in=[GRUPO_ADMINISTRADOR, GRUPO_COORDENADOR]).exists()
    )


def pode_consultar(usuario):
    return usuario.is_authenticated
