from django import forms
from django.db.models import Q

from .models import Professor, Sala, TipoSala


class SalaForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        tipos_ativos = TipoSala.objects.filter(ativo=True)
        if self.instance.pk and self.instance.tipo_id:
            tipos_ativos = TipoSala.objects.filter(
                Q(ativo=True) | Q(pk=self.instance.tipo_id)
            )
        self.fields["tipo"].queryset = tipos_ativos.order_by("nome")

    class Meta:
        model = Sala
        fields = ["codigo", "tipo", "capacidade"]
        labels = {
            "codigo": "Código",
            "tipo": "Tipo",
            "capacidade": "Capacidade",
        }
        error_messages = {
            "codigo": {
                "required": "Informe o código da sala.",
                "unique": "Já existe uma sala com este código.",
            },
            "tipo": {
                "required": "Selecione o tipo da sala.",
                "invalid_choice": "Selecione um tipo de sala válido.",
            },
            "capacidade": {
                "required": "Informe a capacidade da sala.",
                "invalid": "Informe uma capacidade de sala válida.",
            },
        }

    def clean_codigo(self) -> str:
        codigo = self.cleaned_data["codigo"].strip().upper()
        if Sala.objects.filter(codigo__iexact=codigo).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Já existe uma sala com este código.")
        return codigo


class TipoSalaForm(forms.ModelForm):
    class Meta:
        model = TipoSala
        fields = ["nome", "ativo"]
        labels = {
            "nome": "Nome do tipo",
            "ativo": "Tipo ativo",
        }
        error_messages = {
            "nome": {
                "required": "Informe o nome do tipo de sala.",
                "unique": "Já existe um tipo de sala com este nome.",
            },
        }
        widgets = {
            "ativo": forms.CheckboxInput(),
        }

    def clean_nome(self) -> str:
        nome = " ".join(self.cleaned_data["nome"].split())
        if (
            TipoSala.objects.filter(nome__iexact=nome)
            .exclude(pk=self.instance.pk)
            .exists()
        ):
            raise forms.ValidationError("Já existe um tipo de sala com este nome.")
        return nome


class ProfessorForm(forms.ModelForm):
    class Meta:
        model = Professor
        fields = ["matricula", "nome", "email", "area"]
        labels = {
            "matricula": "Matrícula",
            "nome": "Nome",
            "email": "E-mail",
            "area": "Área",
        }
        error_messages = {
            "matricula": {
                "required": "Informe a matrícula do professor.",
                "unique": "Já existe um professor com esta matrícula.",
            },
            "nome": {
                "required": "Informe o nome do professor.",
            },
            "email": {
                "required": "Informe o e-mail do professor.",
                "invalid": "Informe um e-mail válido.",
                "unique": "Já existe um professor com este e-mail.",
            },
            "area": {
                "required": "Informe a área ou curso do professor.",
            },
        }

    def clean_matricula(self) -> str:
        matricula = self.cleaned_data["matricula"].strip().upper()
        if Professor.objects.filter(matricula__iexact=matricula).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Já existe um professor com esta matrícula.")
        return matricula

    def clean_email(self) -> str:
        email = self.cleaned_data["email"].strip().lower()
        if Professor.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Já existe um professor com este e-mail.")
        return email
