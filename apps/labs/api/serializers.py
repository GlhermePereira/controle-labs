from rest_framework import serializers

from apps.labs.models import Professor, Sala, UsoSala


class SerializadorSala(serializers.ModelSerializer):
    class Meta:
        model = Sala
        fields = ["id", "codigo", "tipo", "capacidade", "status", "ativo"]
        read_only_fields = ["status", "ativo"]


class SerializadorProfessor(serializers.ModelSerializer):
    class Meta:
        model = Professor
        fields = ["id", "matricula", "nome", "email", "area", "ativo"]
        read_only_fields = ["ativo"]


class SerializadorInicioUso(serializers.Serializer):
    sala_id = serializers.PrimaryKeyRelatedField(source="sala", queryset=Sala.objects.all())
    professor_id = serializers.PrimaryKeyRelatedField(source="professor", queryset=Professor.objects.all())


class SerializadorCredenciais(serializers.Serializer):
    email = serializers.EmailField()
    senha = serializers.CharField(write_only=True)


class SerializadorToken(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()


class SerializadorErro(serializers.Serializer):
    erro = serializers.CharField()


class SerializadorUsoSala(serializers.ModelSerializer):
    sala = SerializadorSala(read_only=True)
    professor = SerializadorProfessor(read_only=True)

    class Meta:
        model = UsoSala
        fields = ["id", "sala", "professor", "entrada_em", "saida_em", "status_uso", "observacao"]
