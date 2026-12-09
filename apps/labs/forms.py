from django import forms

from .models import Professor, Sala


class SalaForm(forms.ModelForm):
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
