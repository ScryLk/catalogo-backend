from rest_framework.permissions import BasePermission, SAFE_METHODS
from .models import TeamMember, TeamCatalog


class IsOwnerOrShared(BasePermission):
    """Permite acesso ao dono do recurso ou a membros com permissões via compartilhamento de equipe."""

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user.is_authenticated:
            return False

        # Catalog
        if hasattr(obj, 'owner'):
            if obj.owner_id == user.id:
                return True
            # Compartilhado com equipes que o usuário participa
            team_ids = TeamMember.objects.filter(user=user).values_list('team_id', flat=True)
            return TeamCatalog.objects.filter(team_id__in=team_ids, catalog_id=obj.id).exists()

        # Team: owner ou membro
        if hasattr(obj, 'owner') and hasattr(obj, 'members'):
            if obj.owner_id == user.id:
                return True
            return TeamMember.objects.filter(team=obj, user=user).exists()

        return False


class CanEditCatalog(BasePermission):
    """Permite edição do catálogo ao owner ou a equipes com permissão 'edit'."""

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        if not user.is_authenticated:
            return False
        if obj.owner_id == user.id:
            return True
        team_ids = TeamMember.objects.filter(user=user).values_list('team_id', flat=True)
        return TeamCatalog.objects.filter(team_id__in=team_ids, catalog_id=obj.id, permissions='edit').exists()
