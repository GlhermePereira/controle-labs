from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import OperadorAlmoxarifado, Professor, Sala, TipoSala, UsoSala


@admin.register(OperadorAlmoxarifado)
class OperadorAdmin(UserAdmin):
    ordering = ("email",)
    list_display = ("email", "nome", "ativo", "is_staff")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Informações", {"fields": ("nome", "ativo")}),
        ("Permissões", {"fields": ("is_staff", "is_superuser", "groups", "user_permissions")}),
    )
    add_fieldsets = ((None, {"classes": ("wide",), "fields": ("email", "nome", "password1", "password2")}),)


@admin.register(Sala)
class SalaAdmin(admin.ModelAdmin):
    list_display = ("codigo", "tipo", "capacidade", "status", "ativo")
    list_filter = ("status", "tipo", "ativo")


@admin.register(TipoSala)
class TipoSalaAdmin(admin.ModelAdmin):
    list_display = ("nome", "ativo")
    list_filter = ("ativo",)
    search_fields = ("nome",)


@admin.register(Professor)
class ProfessorAdmin(admin.ModelAdmin):
    list_display = ("matricula", "nome", "email", "area", "ativo")


@admin.register(UsoSala)
class UsoSalaAdmin(admin.ModelAdmin):
    list_display = ("sala", "professor", "entrada_em", "saida_em", "status_uso")
