from rest_framework import serializers
from .models import User, Catalog, Team, TeamMember, TeamCatalog


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, min_length=6)

    class Meta:
        model = User
        fields = ("id", "name", "email", "plan", "created_at", "password")
        read_only_fields = ("id", "created_at")

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class CatalogTeamLinkSerializer(serializers.ModelSerializer):
    team_name = serializers.ReadOnlyField(source="team.name")

    class Meta:
        model = TeamCatalog
        fields = ("id", "team", "team_name", "permissions")
        read_only_fields = ("id",)


class CatalogSerializer(serializers.ModelSerializer):
    owner_email = serializers.ReadOnlyField(source="owner.email")
    # Permitir null no payload e normalizar abaixo
    config = serializers.JSONField(required=False, allow_null=True)
    pdf_url = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    team_links = CatalogTeamLinkSerializer(many=True, read_only=True)

    class Meta:
        model = Catalog
        fields = ("id", "owner", "owner_email", "title", "config", "pdf_url", "updated_at", "team_links")
        read_only_fields = ("id", "updated_at", "owner", "team_links")

    def validate(self, attrs):
        # Normaliza valores nulos enviados pelo frontend
        if attrs.get("config", None) is None:
            attrs["config"] = {}
        if attrs.get("pdf_url", None) is None:
            attrs["pdf_url"] = ""
        return attrs


class TeamSerializer(serializers.ModelSerializer):
    owner_email = serializers.ReadOnlyField(source="owner.email")

    class Meta:
        model = Team
        fields = ("id", "owner", "owner_email", "name", "created_at")
        read_only_fields = ("id", "created_at", "owner")


class TeamMemberSerializer(serializers.ModelSerializer):
    team_name = serializers.ReadOnlyField(source="team.name")
    user_email = serializers.ReadOnlyField(source="user.email")

    class Meta:
        model = TeamMember
        fields = ("id", "team", "team_name", "user", "user_email", "role", "joined_at")
        read_only_fields = ("id", "joined_at")


class TeamCatalogSerializer(serializers.ModelSerializer):
    team_name = serializers.ReadOnlyField(source="team.name")
    catalog_title = serializers.ReadOnlyField(source="catalog.title")
    shared_by_email = serializers.ReadOnlyField(source="shared_by.email")

    class Meta:
        model = TeamCatalog
        fields = ("id", "team", "team_name", "catalog", "catalog_title", "permissions", "shared_by", "shared_by_email")
        read_only_fields = ("id", "shared_by")


class AddMemberInputSerializer(serializers.Serializer):
    """Payload para adicionar integrante ao time por e-mail apenas."""
    email = serializers.EmailField(required=True)
    role = serializers.ChoiceField(choices=[c[0] for c in TeamMember.ROLE_CHOICES], required=False, default="viewer")

    def validate(self, attrs):
        email = attrs.get("email")
        if not email:
            raise serializers.ValidationError("Informe 'email'.")
        return attrs
