from django import forms

from .models import Professor, Sala


class SalaForm(forms.ModelForm):
    class Meta:
        model = Sala
        fields = ["codigo", "tipo", "capacidade"]

    def clean_codigo(self) -> str:
        codigo = self.cleaned_data["codigo"].strip().upper()
        if Sala.objects.filter(codigo__iexact=codigo).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Já existe uma sala com este código.")
        return codigo


class ProfessorForm(forms.ModelForm):
    class Meta:
        model = Professor
        fields = ["matricula", "nome", "email", "area"]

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
